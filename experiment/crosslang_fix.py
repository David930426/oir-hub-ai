"""Cross-language improvements, chosen on dev and checked once on test (follows crosslang.py).

crosslang.py showed that with an English input most of the loss is in the search: the right
Chinese bulletin is among the five candidates in 68.8% of cases instead of 87.5%. The fixes
therefore bring the English input back to Chinese before searching ("query translation", the
standard cross-language retrieval approach):

    E0  M5-en as in crosslang.py: search with the English text, gate with Chinese + English words
    E1  search with a Chinese translation of the input; the LLM still reads the English input
    E2  full pivot: translate the input to Chinese and run M5 exactly as for a Chinese input
    E3  both searches: candidates alternate between the English and the Chinese search
    B5p the best rule (type gate + BM25) on the Chinese translation - does the pivot rescue rules too?

E0-E3 share one type gate (Chinese words on the Chinese translation of the title, English words on
the English title), so they differ only in the search and in what the LLM reads.

All English inputs are Qwen's translations of the Chinese originals (crosslang.py), so the
Chinese translation is a round trip zh -> en -> zh. It can recover some of the original wording,
which makes E1-E3 a little optimistic; the paper should say so.

    python experiment/crosslang_fix.py --model qwen3:4b

Output: experiment/runs/crosslang_fix_<model>.md
"""

import argparse
import hashlib
import json
import re
import sys
import time

import requests

import crosslang as X
import run as R
from core import corpus as C
from core import methods as M
from core.metrics import mcnemar_exact

BACK = C.CACHE / "translations_zh.jsonl"
SYS_ZH = ("You translate English university announcements into Traditional Chinese (Taiwan). Translate "
          'everything, keep names, dates, numbers and links. Put only the Chinese translation in the "chinese" field.')
SYS_ZH_TITLE = ("You translate the title of an English university announcement into Traditional Chinese (Taiwan). "
                "The user gives the title and, for context only, the start of the announcement. Put only the "
                'Chinese title in the "chinese" field.')


def _ask_zh(user, model, seed, system):
    req = {"model": model, "stream": False, "think": False,
           "format": {"type": "object", "properties": {"chinese": {"type": "string"}}, "required": ["chinese"]},
           "options": {"temperature": 0 if seed == 0 else 0.3, "seed": seed, "num_ctx": 8192, "num_predict": 4096},
           "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    r = requests.post(M.OLLAMA, json=req, timeout=900)
    r.raise_for_status()
    content = r.json()["message"]["content"]
    try:
        return json.loads(content)["chinese"].strip()
    except (ValueError, KeyError):  # cut off at num_predict: keep what was written
        m = re.search(r'"chinese"\s*:\s*"(.*)', content, re.S)
        return (m.group(1) if m else content).replace("\\n", "\n").replace('\\"', '"').strip()


def _chinese(user, model, system, tries=3):
    """Retry when the answer is still mostly English or echoes the prompt."""
    bad = lambda s: (1 - X.cjk_share(s)) + bool(re.match(r"\s*(title|標題)\s*[:：]", s, re.I) or not s.strip())
    best = None
    for seed in range(tries):
        out = re.sub(r"^\s*(title|標題)\s*[:：]\s*", "", _ask_zh(user, model, seed, system), flags=re.I)
        if best is None or bad(out) < bad(best):
            best = out
        if X.cjk_share(best) >= 0.3:  # announcements keep English names and links, so not 100%
            break
    return best


def back_translations(en_cases, model):
    cache = {}
    if BACK.exists():
        for line in BACK.open(encoding="utf-8"):
            row = json.loads(line)
            cache[row["key"]] = row
    out = {}
    for k, c in enumerate(en_cases, 1):
        q = c["query"]
        key = hashlib.md5(json.dumps([model, q["title"], q["text"]], ensure_ascii=False).encode()).hexdigest()
        if key not in cache:
            t0 = time.time()
            text = _chinese(q["text"], model, SYS_ZH) if q["text"].strip() else ""
            title = _chinese(f"Title: {q['title']}\n\nStart of the announcement (context only):\n{q['text'][:300]}",
                             model, SYS_ZH_TITLE)
            row = {"key": key, "case_id": c["case_id"], "model": model, "title": title, "text": text,
                   "seconds": round(time.time() - t0, 1)}
            with BACK.open("a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            cache[key] = row
            print(f"  back-translated {k}/{len(en_cases)} {c['case_id']} ({row['seconds']} s)", flush=True)
        out[c["case_id"]] = cache[key]
    return out


def gated(en_title, zh_title):
    hit = M.NEW_TYPES.search(zh_title) or X.NEW_TYPES_EN.search(en_title)
    return bool(hit) and not re.search(r"志工|volunteer", en_title + zh_title, re.I)


def ask(case, sig):
    """M2's LLM call on `case` with `sig`'s candidates (label, target)."""
    m = M.LLM("M2 LLM + candidates")
    label, target, _ = m.predict(case, sig)
    return label, target


def merged(sig_en, sig_zh, k=M.TOP_LLM):
    """Candidates alternating between the English and the Chinese search, duplicates removed."""
    out = []
    for a, b in zip(sig_en.get("by_cos", []), sig_zh.get("by_cos", [])):
        for d in (b, a):
            if d not in out:
                out.append(d)
        if len(out) >= k:
            break
    return {"by_cos": out[:k], "docs": {**sig_en.get("docs", {}), **sig_zh.get("docs", {})}}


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
    lib = C.Library.load()
    sig_dev_orig = M.signals(dev, lib)
    b5 = M.TypeGate("B5", M.BM25())
    b5.tune(dev, gold, sig_dev_orig)                       # thresholds from the Chinese dev split

    views = {}
    for name, split in (("dev", dev), ("test", test)):
        tr = X.translations(split, args.translator)
        en = [{**c, "query": {**c["query"], "title": tr[c["case_id"]]["title"], "text": tr[c["case_id"]]["text"]}}
              for c in split]
        bt = back_translations(en, args.translator)
        zh = [{**c, "query": {**c["query"], "title": bt[c["case_id"]]["title"], "text": bt[c["case_id"]]["text"]}}
              for c in split]
        views[name] = (en, zh,
                       M.signals(en, lib, rerank=False, cache_name="signals_crosslang"),
                       M.signals(zh, lib, rerank=False, cache_name="signals_crosslang"))

    M.LLM_MODEL = args.model
    M.render_user.__defaults__ = (True, X.EN_IN_CHARS, M.CAND_CHARS)  # room for the whole translation
    variants = ["E0", "E1", "E2", "E3", "B5p"]
    right, recall = {}, {}
    for name, (en, zh, s_en, s_zh) in views.items():
        for v in variants:
            right[name, v] = []
        for c_en, c_zh in zip(en, zh):
            cid = c_en["case_id"]
            g = gold[cid]
            gate = gated(c_en["query"]["title"], c_zh["query"]["title"])
            preds = {
                "E0": (M.N, None) if gate else ask(c_en, s_en[cid]),
                "E1": (M.N, None) if gate else ask(c_en, s_zh[cid]),
                "E2": (M.N, None) if gate else ask(c_zh, s_zh[cid]),
                "E3": (M.N, None) if gate else ask(c_en, merged(s_en[cid], s_zh[cid])),
                "B5p": b5.predict(c_zh, s_zh[cid])[:2],
            }
            for v, (label, target) in preds.items():
                right[name, v].append(int(R.outcome(g["label"], g["target"], label, target).startswith("correct")))
        need = [(c, z) for c, z in zip(en, zh) if gold[c["case_id"]]["label"] != M.N and s_en[c["case_id"]].get("kb_size")]
        for way, f in (("English search", lambda c, z: s_en[c["case_id"]]["by_cos"][:5]),
                       ("Chinese-translation search", lambda c, z: s_zh[z["case_id"]]["by_cos"][:5]),
                       ("both, alternating", lambda c, z: merged(s_en[c["case_id"]], s_zh[c["case_id"]])["by_cos"])):
            hit = sum(bool(set(gold[c["case_id"]]["target"].split("|")) & set(f(c, z))) for c, z in need)
            recall[name, way] = f"{100 * hit / len(need):.1f}% ({hit}/{len(need)})"
        for v in variants:
            print(f"  {name} {v}: {sum(right[name, v])}/{len(en)}", flush=True)

    pct = lambda xs: f"{100 * sum(xs) / len(xs):.1f}%"
    llm = ["E0", "E1", "E2", "E3"]
    best = max(llm, key=lambda v: (sum(right["dev", v]), -llm.index(v)))
    L = [f"# Cross-language improvements - {args.model}\n",
         "English input, Chinese knowledge base. The LLM variant is chosen on dev; test is reported once. "
         "Chinese-input M5 on test: 71.7%.\n",
         "| variant | dev (80) | test (120) | test vs E0: only variant right / only E0 right, p |",
         "|---|---|---|---|"]
    desc = {"E0": "E0 search in English (M5-en)", "E1": "E1 search with Chinese translation, LLM reads English",
            "E2": "E2 everything in Chinese translation", "E3": "E3 both searches alternating, LLM reads English",
            "B5p": "B5p best rule on Chinese translation"}
    for v in variants:
        mc = mcnemar_exact(right["test", v], right["test", "E0"])
        cmp = "–" if v == "E0" else f"{mc['a_only']} / {mc['b_only']}, p = {mc['p']:.4f}"
        L.append(f"| {desc[v]}{' **(chosen on dev)**' if v == best else ''} | {pct(right['dev', v])} | "
                 f"{pct(right['test', v])} | {cmp} |")
    L += ["", "## Is the right old bulletin among the 5 candidates?\n",
          "| search | dev | test |", "|---|---|---|",
          *[f"| {w} | {recall['dev', w]} | {recall['test', w]} |"
            for w in ("English search", "Chinese-translation search", "both, alternating")],
          "", "The English inputs are translations of the Chinese originals, so the Chinese translation is a "
          "round trip and may recover some original wording: E1-E3 and B5p are slightly optimistic.", ""]
    out = C.EXP / "runs" / f"crosslang_fix_{args.model.replace(':', '-')}.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    print(f"-> {out}")


if __name__ == "__main__":
    main()
