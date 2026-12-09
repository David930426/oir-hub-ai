"""Put every teammate's laptop run side by side (see TEAM_GUIDE.md).

    python experiment/team_compare.py                    # compares everyone with david
    python experiment/team_compare.py --reference clau

Reads experiment/team_results/<name>/hardware.json and <name>/<model>/predictions.csv and writes
experiment/team_results/SUMMARY.md with four tables:

    1 the laptops
    2 accuracy of every method on every laptop (test, 120 cases)
    3 speed: median seconds per LLM answer and the total run time
    4 reproducibility: how often a laptop gives exactly the same answer as the reference laptop
"""

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from core.metrics import mcnemar_exact

OUT = Path(__file__).resolve().parent / "team_results"
ORDER = ["B0", "B1", "B2", "B3", "B4", "B5", "M1", "M2", "M3", "M4", "M5"]


def load(person_dir, model_dir):
    rows, calls = {}, {}
    with open(model_dir / "predictions.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            code = r["condition"].split()[0]
            info = json.loads(r["info"] or "{}")
            if info.get("latency_s"):  # M4/M5 can reuse M2's identical call (same case, same time): count it once
                calls[r["split"], r["case_id"], info["latency_s"]] = info["latency_s"]
            if r["split"] != "test":
                continue
            rows[code, r["case_id"]] = {"ok": r["result"].startswith("CORRECT"),
                                        "answer": (r["pred"], r["pred_target"]),
                                        "latency": info.get("latency_s"), "json": info.get("json")}
    run_info = json.loads((model_dir / "run_info.json").read_text(encoding="utf-8")) \
        if (model_dir / "run_info.json").exists() else {}
    return rows, {**run_info, "llm_minutes": round(sum(calls.values()) / 60, 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reference", default="david", help="the laptop the others are compared with")
    args = ap.parse_args()

    people = sorted(p for p in OUT.iterdir() if p.is_dir()) if OUT.exists() else []
    if not people:
        sys.exit("No results yet in experiment/team_results/")
    hw = {p.name: json.loads((p / "hardware.json").read_text(encoding="utf-8")) if (p / "hardware.json").exists() else {}
          for p in people}
    data, info = {}, {}
    for p in people:
        for m in sorted(d for d in p.iterdir() if d.is_dir() and (d / "predictions.csv").exists()):
            data[p.name, m.name], info[p.name, m.name] = load(p, m)
    models = sorted({m for _, m in data})
    names = [p.name for p in people]

    L = ["# Team results: the same experiment on different laptops\n",
         f"Made by `team_compare.py`. Test split, 120 cases, answer key labels_oir_total.csv. "
         f"Reference laptop: **{args.reference}**.\n",
         "## 1 The laptops\n", "| who | CPU | RAM | GPU | OS | Ollama |", "|---|---|---|---|---|---|"]
    for n in names:
        h = hw[n]
        L.append(f"| {n} | {h.get('cpu', '?')} {h.get('cpu_cores', '')} | {h.get('ram_gb', '?')} GB" + (f" ({h['ram_modules']})" if h.get('ram_modules') else "") + f" | {h.get('gpu', '?')} | "
                 f"{h.get('os', '?').split(' (')[0]} | {str(h.get('ollama', '?')).splitlines()[0] if h.get('ollama') else '?'} |")
    ran_on = []
    for n in names:
        for m, ps in hw[n].get("ollama_ps", {}).items():
            proc = re.search(r"(\d+%\s*GPU|\d+%/\d+%\s*CPU/GPU|\d+%\s*CPU)", ps)
            ran_on.append(f"{n} / {m}: {proc.group(1) if proc else 'unknown'}")
    if ran_on:
        L += ["", "Where the model ran (from `ollama ps`): " + "; ".join(ran_on) + "."]

    # The rule methods (B0-B5) do not use the LLM: on the same input files they give the same
    # answers on every laptop. B0, B1, B3 and B5 are pure text rules and must match exactly; if
    # they differ, that laptop read different inputs and its LLM accuracy is not comparable either
    # (its speed still is). B2 (e5) and B4 (reranker) run small neural models, whose float rounding
    # differs a little between an NVIDIA GPU, a CPU and an Apple chip: on a near-tie between two
    # almost identical old bulletins they can pick the other one. A few such cases are fine.
    TEXT_RULES, NEURAL_RULES, NEURAL_OK = ("B0", "B1", "B3", "B5"), ("B2", "B4"), 3
    ref_any = next((data[k] for k in data if k[0] == args.reference), None)
    bad, ties = {}, {}
    if ref_any:
        for (n, m), rows in data.items():
            diff = [(c, cid) for (c, cid), v in rows.items() if c.startswith("B") and (c, cid) in ref_any
                    and v["answer"] != ref_any[c, cid]["answer"]]
            text = [d for d in diff if d[0] in TEXT_RULES]
            neural = [d for d in diff if d[0] in NEURAL_RULES]
            if text or len(neural) > NEURAL_OK:
                bad[n, m] = len(diff)
            elif neural:
                ties[n, m] = neural
    L += ["", "## Data check\n"]
    if bad:
        L += [f"**Not comparable:** the rule methods (B0-B5) give different answers than on {args.reference}'s "
              "laptop, so these runs read different input files. Their accuracy and reproducibility rows below "
              "must not be used; their speed can be. Fix: see TEAM_GUIDE.md, 'If team_run.py stops'.\n",
              *[f"- {n} / {m}: {k} rule answers differ" for (n, m), k in sorted(bad.items())]]
    else:
        L.append(f"OK: the text rules (B0, B1, B3, B5) give exactly the same answers on every laptop as on "
                 f"{args.reference}'s, so all laptops read the same input files.")
    if ties:
        L += ["", "Neural rules (B2 e5, B4 reranker): a few answers differ because of float rounding on a "
              "near-tie between two almost identical old bulletins (different GPU or chip). Not a data problem:"]
        L += [f"- {n} / {m}: " + ", ".join(f"{c} {cid}" for c, cid in d) for (n, m), d in sorted(ties.items())]

    for m in models:
        who = [n for n in names if (n, m) in data]
        L += ["", f"## 2 Accuracy - {m}\n", "| method | " + " | ".join(who) + " |", "|---|" + "---|" * len(who)]
        for code in ORDER:
            cells = []
            for n in who:
                oks = [v["ok"] for (c, _), v in data[n, m].items() if c == code]
                cells.append(f"{100 * sum(oks) / len(oks):.1f}%" if oks else "–")
            if any(c != "–" for c in cells):
                L.append(f"| {code} | " + " | ".join(cells) + " |")

    L += ["", "## 3 Speed\n",
          "Median seconds per LLM answer (M2, every test case calls the LLM). *LLM minutes* adds up the measured time "
          "of every LLM call of the run (M1-M5, dev and test, each call once). A call reused from the cache keeps the "
          "time measured when that laptop first made it, so this column is fair on every laptop. *Wall-clock minutes* "
          "is how long team_run.py took this time: shorter when saved answers were reused (a rerun).\n",
          "| model | who | M2 median s | M2 slowest 10% s | valid JSON (M2) | LLM minutes | wall-clock minutes |",
          "|---|---|---|---|---|---|---|"]
    for m in models:
        for n in names:
            if (n, m) not in data:
                continue
            m2 = [v for (c, _), v in data[n, m].items() if c == "M2"]
            lat = [v["latency"] for v in m2 if v["latency"] is not None]
            valid = sum(v["json"] == "valid" for v in m2)
            L.append(f"| {m} | {n} | {np.median(lat):.1f} | {np.percentile(lat, 90):.1f} | "
                     f"{100 * valid / len(m2):.1f}% | {info[n, m]['llm_minutes']} | {info[n, m].get('minutes', '–')} |" if lat else
                     f"| {m} | {n} | – | – | – | – | {info[n, m].get('minutes', '–')} |")

    L += ["", f"## 4 Reproducibility: same answer as {args.reference}?\n",
          "Same answer = same label and same old bulletin. At temperature 0 a model should answer the same on "
          "every laptop; different GPUs, drivers or Ollama versions can still change a few answers.\n",
          "| model | method | who | same answer | accuracy there vs here | only there right / only here right, p |",
          "|---|---|---|---|---|---|"]
    for m in models:
        if (args.reference, m) not in data:
            continue
        ref = data[args.reference, m]
        for code in ("M2", "M5"):
            for n in names:
                if n == args.reference or (n, m) not in data:
                    continue
                keys = [k for k in ref if k[0] == code and k in data[n, m]]
                if not keys:
                    continue
                same = sum(ref[k]["answer"] == data[n, m][k]["answer"] for k in keys)
                a = [int(data[n, m][k]["ok"]) for k in keys]
                b = [int(ref[k]["ok"]) for k in keys]
                mc = mcnemar_exact(a, b)
                L.append(f"| {m} | {code} | {n} | {100 * same / len(keys):.1f}% ({same}/{len(keys)}) | "
                         f"{100 * sum(a) / len(a):.1f}% vs {100 * sum(b) / len(b):.1f}% | "
                         f"{mc['a_only']} / {mc['b_only']}, p = {mc['p']:.3f} |")

    out = OUT / "SUMMARY.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    print(f"-> {out}")


if __name__ == "__main__":
    main()
