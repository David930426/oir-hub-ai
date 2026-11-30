"""Improvement variants of M5 (type gate + LLM), chosen on the dev split and then checked once on test.

The analysis of M5's errors pointed at two causes: the gold bulletin is not among the five
candidates (retrieval), and a new cycle of the same program is called NEW (missed UPDATE). On dev,
"an older post has the same title apart from the cycle" is almost always an UPDATE (25 of 26), but
the newest such post is the right target only 62% of the time - so the title match should decide
the label, or be told to the model, while the model picks the target.

    M5  type gate + LLM with the top-5 e5 candidates (as in run.py)
    H1  M5, then: if the LLM said NEW but an older post has the same cycle-free title, UPDATE
        that post (the newest one if several)
    H2  type gate + LLM whose prompt marks the candidates with the same cycle-free title
    H3  H2 with the top-10 e5 candidates (the best retrieval option on dev)

    python experiment/variants.py --model qwen3:4b

Output: experiment/runs/variants_<model>.md
"""

import argparse
import sys

import run as R
from core import corpus as C
from core import methods as M
from core.metrics import mcnemar_exact

SAME_TITLE = 0.95  # dev: the label is right in 25 of 26 cases at this cut-off


def gated(case):
    t = case["query"]["title"]
    return bool(M.NEW_TYPES.search(t)) and "志工" not in t


def same_title(sig):
    return {d for d, v in sig.get("title_sim", {}).items() if v >= SAME_TITLE}


def ask(case, sig, k, hint):
    view = {"by_cos": sig["by_cos"][:k], "docs": sig["docs"]}
    user, cands = M.render_user(case, view)
    if hint:
        marked = [f"C{i + 1}" for i, d in enumerate(cands) if d in same_title(sig)]
        if marked:
            user += (f"\n\nNOTE: {', '.join(marked)} {'has' if len(marked) == 1 else 'have'} the same title "
                     "as the incoming announcement apart from the year or term.")
    try:
        v, _ = M.call_llm([{"role": "system", "content": M.SYSTEM}, {"role": "user", "content": user}], M.Verdict)
    except Exception:
        return M.N, None
    slot = int(v.target[1:]) if v.label != M.N and v.target != "NONE" else None
    return v.label, (cands[slot - 1] if slot and slot <= len(cands) else None)


def predict(variant, case, sig):
    if gated(case):
        return M.N, None
    if variant in ("M5", "H1"):
        label, target = ask(case, sig, 5, hint=False)
        if variant == "H1" and label == M.N and same_title(sig):
            return M.U, max(same_title(sig), key=lambda d: sig["docs"][d]["date"])
        return label, target
    return ask(case, sig, 5 if variant == "H2" else 10, hint=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=M.LLM_MODEL)
    ap.add_argument("--labels", default="experiment/data/labels_oir_total.csv")
    args = ap.parse_args()
    M.LLM_MODEL = args.model
    sys.stdout.reconfigure(encoding="utf-8")

    gold = R.read_labels(args.labels)
    cases = R.load_cases(gold)
    dev, test = R.split(cases, gold)
    sig = M.signals(cases, C.Library.load(), rerank=False)
    variants = ["M5", "H1", "H2", "H3"]
    right = {}
    for name, split in (("dev", dev), ("test", test)):
        for v in variants:
            right[name, v] = []
            for c in split:
                g = gold[c["case_id"]]
                label, target = predict(v, c, sig[c["case_id"]])
                right[name, v].append(int(R.outcome(g["label"], g["target"], label, target).startswith("correct")))
            print(f"  {name} {v}: {sum(right[name, v])}/{len(split)}")

    pct = lambda xs: f"{100 * sum(xs) / len(xs):.1f}% ({sum(xs)})"
    best = max(variants, key=lambda v: (sum(right["dev", v]), -variants.index(v)))
    L = [f"# Improvement variants - {args.model}\n",
         "Exact accuracy. The variant is chosen on dev; test is reported once for that choice.\n",
         "| variant | dev (80) | test (120) | test vs M5: only variant right / only M5 right, p |",
         "|---|---|---|---|"]
    for v in variants:
        mc = mcnemar_exact(right["test", v], right["test", "M5"])
        cmp = "–" if v == "M5" else f"{mc['a_only']} / {mc['b_only']}, p = {mc['p']:.4f}"
        L.append(f"| {v}{' (chosen on dev)' if v == best else ''} | {pct(right['dev', v])} | {pct(right['test', v])} | {cmp} |")
    out = C.EXP / "runs" / f"variants_{args.model.replace(':', '-')}.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    print(f"-> {out}")


if __name__ == "__main__":
    main()
