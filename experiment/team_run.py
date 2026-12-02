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
            "ollama": sh(["ollama", "--version"]).replace("ollama version is ", ""),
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True, help="your name, lowercase, e.g. clau")
    ap.add_argument("--models", default=",".join(MODELS))
    ap.add_argument("--copy-existing", action="store_true",
                    help="do not run; save the newest run of each model that is already in experiment/runs")
    args = ap.parse_args()
    name = re.sub(r"[^\w-]+", "", args.name.lower())
    models = [m.strip() for m in args.models.split(",") if m.strip()]
    (OUT / name).mkdir(parents=True, exist_ok=True)
    hw = hardware()
    print(json.dumps(hw, indent=2, ensure_ascii=False))

    if not args.copy_existing:
        if not all(sh(["ollama", "show", m]) for m in models):
            missing = [m for m in models if not sh(["ollama", "show", m])]
            sys.exit(f"Ollama does not have {', '.join(missing)} yet - run: ollama pull {missing[0]}  (see TEAM_GUIDE.md)")
        manifest = [json.loads(l) for l in (EXP / "data" / "files_manifest.jsonl").open(encoding="utf-8")]
        if not all((EXP / "data" / m["file"]).exists() for m in manifest):
            print("== downloading the 200 input files (first time only)")
            subprocess.run([sys.executable, "experiment/fetch_files.py"], cwd=ROOT, check=True)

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
