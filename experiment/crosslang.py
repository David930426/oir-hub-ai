"""Cross-language test: the incoming announcement is in English, the knowledge base stays Chinese.

Each test input (title + the first 2,000 characters, what the LLM sees anyway) is translated to
English by a local model. Every method then runs twice on the same 120 test cases:

    zh  the original Chinese text, cut to the same 2,000 characters (the control)
    en  its English translation (the cross-language condition)

The only difference between the two is the language, so the drop from zh to en is the cost of
crossing languages. Thresholds and the type gate are taken from the Chinese dev split, as a
deployed system would be. The LLM sees the whole translation (English needs about three times as
many characters as Chinese for the same content).

M5-en adds English translations of the type-gate words. They are a direct translation of the
Chinese list, written before looking at any translated input, so nothing is tuned on test.

    python experiment/crosslang.py --model qwen3:4b
    python experiment/crosslang.py --model phi4-mini        (reuses Qwen's translations)

Output: experiment/runs/crosslang_<model>.md, and runs/crosslang_translations.csv for checking
the translations by hand.
"""

import argparse
import csv
import hashlib
import json
import re
import sys
import time

import requests

import run as R
from core import corpus as C
from core import methods as M
from core.metrics import mcnemar_exact

SRC_CHARS = 2000            # = M.IN_CHARS: the part of the input the LLM reads
EN_IN_CHARS = 8000          # room for the whole English translation of those 2,000 characters
TRANSLATIONS = C.CACHE / "translations_en.jsonl"

NEW_TYPES_EN = re.compile(
    r"admission list|list of (admitted|successful|selected|accepted)|admitted (students|applicants)|"
    r"award(ee)?s? list|list of (award|winner|recipient)|winners|selection results?|admission results?|"
    r"results? announcement|announcement of (the )?results|waitlist results?|"
    r"\bseries\b|job (opening|posting|vacanc)|hiring|recruiting (staff|an? )|contract (staff|position|employee)",
    re.I)


# ---------------------------------------------------------------- translation

SYS = ("You translate Traditional Chinese university announcements into English. Translate everything, "
       'keep names, dates, numbers and links. Put only the English translation in the "english" field.')


SYS_TITLE = ("You translate the title of a Traditional Chinese university announcement into English. The user "
             "gives the title and, for context only, the start of the announcement. Put only the English title "
             'in the "english" field.')


def _ask(user, model, seed, system=SYS):
    # Asked for plain text, Qwen3 wrote its reasoning into the answer ("Okay, let's tackle this
    # translation...") even with think=False and /no_think. A one-field JSON schema stops that, as
    # the schema does for the verdicts. (Asked for title and body as two fields, it often copied
    # the Chinese unchanged.)
    req = {"model": model, "stream": False, "think": False,
           "format": {"type": "object", "properties": {"english": {"type": "string"}}, "required": ["english"]},
           "options": {"temperature": 0 if seed == 0 else 0.3, "seed": seed, "num_ctx": 8192, "num_predict": 4096},
           "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    r = requests.post(M.OLLAMA, json=req, timeout=900)
    r.raise_for_status()
    content = r.json()["message"]["content"]
    try:
        return json.loads(content)["english"].strip()
    except (ValueError, KeyError):  # cut off at num_predict: keep what was written
        m = re.search(r'"english"\s*:\s*"(.*)', content, re.S)
        return (m.group(1) if m else content).replace("\\n", "\n").replace('\\"', '"').strip()


def _bad(out):
    """How wrong a translation looks: Chinese left over, or the instruction echoed back."""
    echoed = bool(re.match(r"\s*(translate\b|title\s*:|context\s*:)", out, re.I)) or not out.strip()
    return cjk_share(out) + echoed


def _ask_english(user, model, system=SYS, tries=3):
    """Retry (with a little randomness) when the answer is still mostly Chinese or echoes the prompt."""
    best = None
    for seed in range(tries):
        out = re.sub(r"^\s*(english\s+)?title\s*:\s*", "", _ask(user, model, seed, system), flags=re.I)
        if best is None or _bad(out) < _bad(best):
            best = out
        if _bad(best) <= 0.05:
            break
    return best


def _translate(title, text, model):
    """(English title, English text). The title gets the start of the body as context: translated
    on its own, a short title gave the model nothing to go on and it invented a different
    university and date."""
    text_en = _ask_english(text, model) if text.strip() else ""
    title_en = _ask_english(f"Title: {title}\n\nStart of the announcement (context only):\n{text[:300]}",
                            model, SYS_TITLE)
    return title_en, text_en


def translations(cases, model):
    cache = {}
    if TRANSLATIONS.exists():
        for line in TRANSLATIONS.open(encoding="utf-8"):
            row = json.loads(line)
            cache[row["key"]] = row
    out = {}
    for k, c in enumerate(cases, 1):
        q = c["query"]
        src = {"title": q["title"], "text": q["text"][:SRC_CHARS]}
        key = hashlib.md5(json.dumps([model, src], ensure_ascii=False).encode()).hexdigest()
        if key not in cache:
            t0 = time.time()
            title, text = _translate(src["title"], src["text"], model)
            row = {"key": key, "case_id": c["case_id"], "model": model, "title": title, "text": text,
                   "seconds": round(time.time() - t0, 1)}
            with TRANSLATIONS.open("a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            cache[key] = row
            print(f"  translated {k}/{len(cases)} {c['case_id']} ({row['seconds']} s)", flush=True)
        out[c["case_id"]] = cache[key]
    return out


def cjk_share(s):
    return len(re.findall(r"[一-鿿]", s)) / max(1, len(re.sub(r"\s", "", s)))


# ---------------------------------------------------------------- methods

class GateEN(M.TypeGate):
    """The type gate with the Chinese words and their English translations."""
    def predict(self, case, sig):
        title = case["query"]["title"]
        if (M.NEW_TYPES.search(title) or NEW_TYPES_EN.search(title)) and not re.search(r"志工|volunteer", title, re.I):
            return M.N, None, {"gated": True}
        return self.inner.predict(case, sig)


def methods():
    return [M.Metadata(), M.Cosine(), M.BM25(), M.Reranker(),
            M.TypeGate("B5 type gate + BM25", M.BM25()),
            M.LLM("M2 LLM + candidates"),
            M.TypeGate("M5 type gate + LLM", M.LLM("M2 LLM + candidates")),
            GateEN("M5-en gate with English words + LLM", M.LLM("M2 LLM + candidates"))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=M.LLM_MODEL)
    ap.add_argument("--translator", default="qwen3:4b")
    ap.add_argument("--labels", default="experiment/data/labels_oir_total.csv")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    gold = R.read_labels(args.labels)
    cases = R.load_cases(gold)
    dev, test = R.split(cases, gold)
    tr = translations(test, args.translator)
    M.LLM_MODEL = args.model

    zh = [{**c, "query": {**c["query"], "text": c["query"]["text"][:SRC_CHARS]}} for c in test]
    en = [{**c, "query": {**c["query"], "title": tr[c["case_id"]]["title"], "text": tr[c["case_id"]]["text"]}}
          for c in test]

    lib = C.Library.load()
    sig_dev = M.signals(dev, lib)                                   # same cache as run.py
    sig = {"zh": M.signals(zh, lib, cache_name="signals_crosslang"),
           "en": M.signals(en, lib, cache_name="signals_crosslang")}

    ms = methods()
    for m in ms:
        m.tune(dev, gold, sig_dev)
    right = {}
    defaults = M.render_user.__defaults__
    for lang, split in (("zh", zh), ("en", en)):
        # zh keeps run.py's 2,000-character view, so its LLM prompts are the cached M2/M5 ones.
        M.render_user.__defaults__ = (True, EN_IN_CHARS if lang == "en" else M.IN_CHARS, M.CAND_CHARS)
        for m in ms:
            if lang == "zh" and m.name.startswith("M5-en"):
                continue
            right[lang, m.name] = []
            for c in split:
                g = gold[c["case_id"]]
                label, target, _ = m.predict(c, sig[lang][c["case_id"]])
                right[lang, m.name].append(int(R.outcome(g["label"], g["target"], label, target).startswith("correct")))
            print(f"  {lang} {m.name}: {sum(right[lang, m.name])}/{len(split)}", flush=True)
    M.render_user.__defaults__ = defaults

    # How often the gold old bulletin is among the e5 candidates, in each language.
    need = [c for c in test if gold[c["case_id"]]["label"] != M.N and sig["zh"][c["case_id"]].get("kb_size")]
    def recall(lang, k):
        hit = sum(bool(set(gold[c["case_id"]]["target"].split("|")) & set(sig[lang][c["case_id"]]["by_cos"][:k]))
                  for c in need)
        return f"{100 * hit / len(need):.1f}% ({hit}/{len(need)})"

    n = len(test)
    pct = lambda xs: f"{100 * sum(xs) / len(xs):.1f}%"
    left = [cjk_share(tr[c["case_id"]]["title"] + tr[c["case_id"]]["text"]) for c in test]
    L = [f"# Cross-language test - {args.model} ({n} test cases)\n",
         f"Input announcement translated to English by {args.translator}; the knowledge base stays Chinese. "
         f"Both columns use the same first {SRC_CHARS} characters of each input. Thresholds and the type gate "
         "come from the Chinese dev split.\n",
         "| method | Chinese input | English input | change | only zh right / only en right, p |",
         "|---|---|---|---|---|"]
    for m in ms:
        a = right.get(("zh", m.name))
        b = right["en", m.name]
        if a is None:
            L.append(f"| {m.name} | – | {pct(b)} | – | – |")
            continue
        mc = mcnemar_exact(a, b)
        L.append(f"| {m.name} | {pct(a)} | {pct(b)} | {100 * (sum(b) - sum(a)) / n:+.1f} | "
                 f"{mc['a_only']} / {mc['b_only']}, p = {mc['p']:.4f} |")
    L += ["", "## Is the right old bulletin among the LLM's candidates? (e5 retrieval)\n",
          "| | Chinese input | English input |", "|---|---|---|",
          f"| top-5 | {recall('zh', 5)} | {recall('en', 5)} |",
          f"| top-10 | {recall('zh', 10)} | {recall('en', 10)} |",
          "", f"Translations: {sum(s > 0.05 for s in left)} of {n} still contain more than 5% Chinese characters "
          "(check runs/crosslang_translations.csv).", ""]
    out = C.EXP / "runs" / f"crosslang_{args.model.replace(':', '-')}.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    with open(C.EXP / "runs" / "crosslang_translations.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["case_id", "title_zh", "title_en", "text_zh", "text_en", "chinese_left"])
        for c, s in zip(test, left):
            t = tr[c["case_id"]]
            w.writerow([c["case_id"], c["query"]["title"], t["title"], c["query"]["text"][:SRC_CHARS], t["text"], f"{s:.2f}"])
    print("\n".join(L))
    print(f"-> {out}")


if __name__ == "__main__":
    main()
