"""Probe experiments: WHY do the language models decide the way they do? (M2 setting, test split)

A1  unrelated candidates - the five candidates are replaced by five random older bulletins that
    have nothing to do with the input (lower half of the e5 ranking, no similar title). Nothing
    can be replaced, so a model that reads the documents answers NEW. The share of UPDATE answers
    measures the bias toward UPDATE.
A2  reversed order - the same five candidates as M2, in reverse order (the prompt header is left
    unchanged, so only the order differs). A model that reads the documents names the same old
    bulletin; a model that leans on position picks the same slot (e.g. C1) instead.

    python experiment/probes.py --model qwen3:4b
    python experiment/probes.py --model phi4-mini
    python experiment/probes.py --model llama3.2:3b

The original order is exactly M2's prompt, so it comes from the cache. Output:
experiment/runs/probes_<model>.md and probes_<model>.csv
"""

import argparse
import csv
import random
import sys
from collections import Counter

import run as R
from core import corpus as C
from core import methods as M
from core.metrics import mcnemar_exact

N_CANDS = M.TOP_LLM


def unrelated(case, sig, lib, gold_targets):
    """Five older bulletins from the lower half of the e5 ranking with no similar title."""
    ranked = sorted(sig["cos"], key=sig["cos"].get, reverse=True)
    pool = [d for d in ranked[max(50, len(ranked) // 2):]
            if d not in sig.get("title_sim", {}) and d not in gold_targets]
    picked = random.Random(case["case_id"]).sample(pool, min(N_CANDS, len(pool)))
    picked.sort(key=sig["cos"].get, reverse=True)  # keep "most similar first" true
    return {"by_cos": picked, "docs": {d: lib.docs[lib.index[d]] for d in picked}}


def ask(case, fake_sig):
    user, cands = M.render_user(case, fake_sig)
    try:
        v, cost = M.call_llm([{"role": "system", "content": M.SYSTEM}, {"role": "user", "content": user}],
                             M.Verdict)
    except Exception as e:
        return {"label": M.N, "target": None, "slot": None, "error": type(e).__name__}
    slot = int(v.target[1:]) if v.label != M.N and v.target != "NONE" else None
    target = cands[slot - 1] if slot and slot <= len(cands) else None
    return {"label": v.label, "target": target, "slot": slot, "error": None}


def pct(n, total):
    return f"{100 * n / total:.1f}% ({n})" if total else "–"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=M.LLM_MODEL)
    ap.add_argument("--labels", default="experiment/data/labels_oir_total.csv")
    args = ap.parse_args()
    M.LLM_MODEL = args.model
    sys.stdout.reconfigure(encoding="utf-8")

    gold = R.read_labels(args.labels)
    cases = R.load_cases(gold)
    _, test = R.split(cases, gold)
    lib = C.Library.load()
    sig = M.signals(test, lib, rerank=False)

    rows = []
    for k, case in enumerate(test, 1):
        cid, s, g = case["case_id"], sig[case["case_id"]], gold[case["case_id"]]
        top = s["by_cos"][:N_CANDS]
        orig = ask(case, s)
        rev = ask(case, {"by_cos": top[::-1], "docs": s["docs"]})
        fake = ask(case, unrelated(case, s, lib, set(g["target"].split("|"))))
        right = lambda a: R.outcome(g["label"], g["target"], a["label"], a["target"]).startswith("correct")
        rows.append({"case_id": cid, "gold": g["label"], "gold_target": g["target"],
                     "orig_label": orig["label"], "orig_target": orig["target"], "orig_slot": orig["slot"],
                     "orig_correct": int(right(orig)),
                     "rev_label": rev["label"], "rev_target": rev["target"], "rev_slot": rev["slot"],
                     "rev_correct": int(right(rev)),
                     "fake_label": fake["label"], "fake_slot": fake["slot"],
                     "errors": " ".join(filter(None, [orig["error"], rev["error"], fake["error"]]))})
        if k % 20 == 0:
            print(f"  {k}/{len(test)}")

    n = len(rows)
    tag = args.model.replace(":", "-")
    out = C.EXP / "runs" / f"probes_{tag}"
    with open(f"{out}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    fake = Counter(r["fake_label"] for r in rows)
    both_upd = [r for r in rows if r["orig_label"] == r["rev_label"] == M.U]
    same_doc = sum(r["orig_target"] == r["rev_target"] for r in both_upd)
    # A pure position follower picks the same slot number in both orders, i.e. a different document.
    same_slot = sum(r["orig_slot"] == r["rev_slot"] and r["orig_target"] != r["rev_target"] for r in both_upd)
    mc = mcnemar_exact([r["orig_correct"] for r in rows], [r["rev_correct"] for r in rows])
    slots = lambda key: ", ".join(f"C{s}: {c}" for s, c in sorted(Counter(r[key] for r in rows if r[key]).items()))

    L = [f"# Probe experiments - {args.model} (M2 setting, {n} test cases)\n",
         "## A1 Unrelated candidates (correct answer: NEW for every case)\n",
         "| answer | share |", "|---|---|",
         *[f"| {lab} | {pct(fake[lab], n)} |" for lab in (M.N, M.U, M.R)],
         "", f"A model that reads the candidates should answer NEW; the UPDATE share is its bias toward "
         f"UPDATE. Slots chosen for UPDATE: {slots('fake_slot') or '–'}.\n",
         "## A2 Reversed candidate order\n",
         "| | original order | reversed order |", "|---|---|---|",
         f"| exact accuracy | {pct(sum(r['orig_correct'] for r in rows), n)} | {pct(sum(r['rev_correct'] for r in rows), n)} |",
         f"| answered UPDATE | {pct(sum(r['orig_label'] == M.U for r in rows), n)} | {pct(sum(r['rev_label'] == M.U for r in rows), n)} |",
         f"| slots chosen | {slots('orig_slot')} | {slots('rev_slot')} |",
         "",
         f"- Same label in both orders: {pct(sum(r['orig_label'] == r['rev_label'] for r in rows), n)}",
         f"- UPDATE in both orders: {len(both_upd)} cases; same old bulletin named: {pct(same_doc, len(both_upd))}; "
         f"same slot but a different bulletin (follows position): {pct(same_slot, len(both_upd))}",
         f"- Exact McNemar, original vs reversed: only original right {mc['a_only']}, only reversed right "
         f"{mc['b_only']}, p = {mc['p']:.4f}",
         ""]
    errs = sum(bool(r["errors"]) for r in rows)
    if errs:
        L.append(f"{errs} cases had a failed call in at least one probe (counted as NEW).\n")
    with open(f"{out}.md", "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))
    print(f"-> {out}.md")


if __name__ == "__main__":
    main()
