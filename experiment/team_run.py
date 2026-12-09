"""Run the main experiment on YOUR laptop and save the results for the team (see TEAM_GUIDE.md).

    python experiment/team_run.py --name alice
    python experiment/team_run.py --name alice --models qwen3:4b          # only one model
    python experiment/team_run.py --name david --copy-existing            # save runs you already have

For every model it runs run.py (all methods, B0-M5) with the team's answer key, records how long
it took, and copies the result into experiment/team_results/<name>/:

    hardware.json             your laptop: CPU, RAM, GPU, OS, Ollama version, CPU or GPU use
    <model>/results.md        the full report of that run
    <model>/predictions.csv   every answer, for comparing laptops case by case
    <model>/run_info.json     total time, start and end

Then commit experiment/team_results/<name>/ (TEAM_GUIDE.md, step 6).
"""

import argparse
import json
import platform
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

EXP = Path(__file__).resolve().parent
ROOT = EXP.parent
LABELS = "experiment/data/labels_oir_total.csv"
OUT = EXP / "team_results"
MODELS = ["qwen3:4b", "phi4-mini", "llama3.2:3b"]


def sh(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=60, shell=isinstance(cmd, str)).stdout.strip()
    except Exception:
        return ""


def cpu_name():
    system = platform.system()
    if system == "Windows":
        return sh(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_Processor).Name"])
    if system == "Darwin":
        return sh(["sysctl", "-n", "machdep.cpu.brand_string"])
    for line in Path("/proc/cpuinfo").read_text().splitlines() if Path("/proc/cpuinfo").exists() else []:
        if line.startswith("model name"):
            return line.split(":", 1)[1].strip()
    return platform.processor()


def hardware():
    try:
        import psutil
        ram = round(psutil.virtual_memory().total / 2**30, 1)
        cores = f"{psutil.cpu_count(logical=False)} cores / {psutil.cpu_count()} threads"
    except ImportError:
        ram, cores = None, ""
    gpu = sh(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"])
    if not gpu and platform.system() == "Darwin" and platform.machine() == "arm64":
        gpu = "Apple Silicon GPU (Metal, shares the RAM)"
    try:
        import torch
        cuda = torch.cuda.is_available()
    except Exception:
        cuda = None
    return {"cpu": cpu_name(), "cpu_cores": cores, "ram_gb": ram, "gpu": gpu or "none found",
            "os": f"{platform.system()} {platform.release()} ({platform.version()})",
            "python": platform.python_version(), "torch_cuda": cuda,
            "ollama": (sh(["ollama", "--version"]).replace("ollama version is ", "").splitlines() or [""])[0],
            "recorded": datetime.now().isoformat(timespec="seconds")}


def newest_run(model, after=0.0):
    tag = re.sub(r"[^\w.-]+", "-", model)
    runs = [p for p in (EXP / "runs").glob(f"*_{tag}") if p.is_dir() and p.stat().st_mtime >= after]
    return max(runs, key=lambda p: p.name) if runs else None  # names start with the date and time


def save(name, model, run, info):
    dest = OUT / name / re.sub(r"[^\w.-]+", "-", model)
    dest.mkdir(parents=True, exist_ok=True)
    for f in ("results.md", "predictions.csv"):
        shutil.copy2(run / f, dest / f)
    (dest / "run_info.json").write_text(json.dumps({**info, "run_folder": run.name}, indent=2), encoding="utf-8")
    print(f"   saved -> {dest.relative_to(ROOT)}")


# ---------------------------------------------------------------- same data on every laptop
#
# The input files (data/files/) are not in git: every laptop downloads them. One teammate's
# laptop once kept input files from an older build of the cases, so 18 of the 120 test cases
# read a different document and every method, the rules included, scored differently. These
# checks stop a run before that can happen again.

TRACKED = ["experiment/data/cases_oir.jsonl", "experiment/data/files_manifest.jsonl",
           "experiment/data/oir_news.jsonl", LABELS]
FINGERPRINT = EXP / "data" / "files_fingerprint.json"
FIX = ("Fix (run in the oir-hub-ai folder), then start team_run.py again:\n"
       "  git checkout -- experiment/data\n"
       "  delete the folder experiment/data/files   (it is downloaded again)\n"
       "  delete the folder experiment/team_results/<your name>")


def check_data_unchanged():
    changed = sh(["git", "status", "--porcelain", "--", *TRACKED])
    if changed:
        sys.exit("STOP: the experiment's data files differ from the team's version:\n"
                 f"{changed}\n(Did you run scrape_oir.py or build_cases.py? Teammates must not.)\n{FIX}")


def fingerprints():
    sys.path.insert(0, str(EXP))
    from core import corpus as C
    import hashlib
    out = {}
    for line in (EXP / "data" / "files_manifest.jsonl").open(encoding="utf-8"):
        m = json.loads(line)
        title, text = C.read_file(EXP / "data" / m["file"])
        out[m["case_id"]] = {"title": title, "text_md5": hashlib.md5(text.encode("utf-8")).hexdigest(),
                             "chars": len(text)}
    return out


def check_inputs():
    """Every input file must have the same title as on the reference laptop; the text may differ
    a little (PDF text extraction can vary between library versions), which is only reported."""
    if not FINGERPRINT.exists():
        print("(no files_fingerprint.json in the repo - input files not checked)")
        return
    ref = json.loads(FINGERPRINT.read_text(encoding="utf-8"))
    mine = fingerprints()
    wrong = [c for c in ref if c not in mine or mine[c]["title"] != ref[c]["title"]]
    if wrong:
        lines = "\n".join(f"  {c}: expected '{ref[c]['title']}', found '{mine.get(c, {}).get('title', 'missing')}'"
                          for c in wrong[:10])
        sys.exit(f"STOP: {len(wrong)} input files are not the team's files:\n{lines}\n{FIX}")
    text_diff = [c for c in ref if mine[c]["text_md5"] != ref[c]["text_md5"]]
    print(f"== input files checked: all {len(ref)} titles match"
          + (f"; {len(text_diff)} texts differ slightly (PDF reader version) - fine" if text_diff else ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True, help="your name, lowercase, e.g. clau")
    ap.add_argument("--models", default=",".join(MODELS))
    ap.add_argument("--copy-existing", action="store_true",
                    help="do not run; save the newest run of each model that is already in experiment/runs")
    ap.add_argument("--make-fingerprint", action="store_true",
                    help="reference laptop only: record every input file's title and text in data/files_fingerprint.json")
    args = ap.parse_args()
    if args.make_fingerprint:
        FINGERPRINT.write_text(json.dumps(fingerprints(), indent=1, ensure_ascii=False), encoding="utf-8")
        sys.exit(f"wrote {FINGERPRINT.relative_to(ROOT)} - commit it")
    name = re.sub(r"[^\w-]+", "", args.name.lower())
    models = [m.strip() for m in args.models.split(",") if m.strip()]
    (OUT / name).mkdir(parents=True, exist_ok=True)
    hw = hardware()
    print(json.dumps(hw, indent=2, ensure_ascii=False))
    old = OUT / name / "hardware.json"
    if old.exists():  # a second run with other models keeps where the earlier models ran
        hw["ollama_ps"] = json.loads(old.read_text(encoding="utf-8")).get("ollama_ps", {})

    if not args.copy_existing:
        if not all(sh(["ollama", "show", m]) for m in models):
            missing = [m for m in models if not sh(["ollama", "show", m])]
            sys.exit(f"Ollama does not have {', '.join(missing)} yet - run: ollama pull {missing[0]}  (see TEAM_GUIDE.md)")
        check_data_unchanged()
        manifest = [json.loads(l) for l in (EXP / "data" / "files_manifest.jsonl").open(encoding="utf-8")]
        if not all((EXP / "data" / m["file"]).exists() for m in manifest):
            print("== downloading the 200 input files (first time only)")
            subprocess.run([sys.executable, "experiment/fetch_files.py"], cwd=ROOT, check=True)
            check_data_unchanged()  # fetch_files rewrites the manifest
        check_inputs()

    for model in models:
        if args.copy_existing:
            run = newest_run(model)
            if not run:
                print(f"== {model}: no run found in experiment/runs - skipped")
                continue
            print(f"== {model}: copying {run.name}")
            save(name, model, run, {"model": model, "copied_existing_run": True})
            continue
        print(f"\n== {model}: running all methods (B0-M5). This takes a while - see TEAM_GUIDE.md for times.")
        start, t0 = datetime.now(), time.time()
        subprocess.run([sys.executable, "experiment/run.py", LABELS, "--model", model], cwd=ROOT, check=True)
        minutes = round((time.time() - t0) / 60, 1)
        # Right after the run the model is still loaded, so `ollama ps` shows whether it ran on
        # the GPU, the CPU, or split between them (a model too big for the VRAM).
        hw.setdefault("ollama_ps", {})[model] = sh(["ollama", "ps"])
        save(name, model, newest_run(model, after=t0 - 1), {
            "model": model, "minutes": minutes, "started": start.isoformat(timespec="seconds"),
            "finished": datetime.now().isoformat(timespec="seconds")})

    (OUT / name / "hardware.json").write_text(json.dumps(hw, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nDone. Now commit experiment/team_results/{name}/ (TEAM_GUIDE.md, step 6).")


if __name__ == "__main__":
    main()
