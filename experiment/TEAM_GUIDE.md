# Team guide: run the experiment on your own laptop

We all run **the same code with the same answer key** on our own laptops. Because every laptop
is different, this tells us two things for the report:

1. **Speed:** how fast is the system on different hardware (GPU vs no GPU, more or less RAM)?
   What is the minimum laptop the OIR office would need?
2. **Reproducibility:** does the same model give the same answers on a different laptop?
   If yes, our accuracy numbers are not a lucky result of one machine.

You do **not** change any code or labels. You only run one command and commit your results folder.

---

## Step 1: install the tools (once)

| Tool | Where | Note |
|---|---|---|
| Git | https://git-scm.com | |
| Python **3.12** | https://www.python.org/downloads/ | Not 3.13 or 3.14: PyTorch has no package for those yet |
| Ollama | https://ollama.com/download | Runs the language models on your laptop |

## Step 2: get the project (a fresh copy, with git)

```powershell
git clone https://github.com/David930426/oir-hub-ai.git
cd oir-hub-ai
```

Use `git clone`. **Do not copy the folder from someone's laptop or USB.** It would bring their
saved answers (`experiment/data/cache/`) with it, and you would measure their laptop instead of yours.

If you already have the project from before: `git pull`.

## Step 3: set up Python (once)

**Windows:**
```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements-gpu.txt     # ONLY if you have an NVIDIA GPU
pip install -r requirements.txt
```

**Mac:**
```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt         # skip requirements-gpu.txt on a Mac
```

## Step 4: download the language models (once, about 7 GB)

Start the Ollama app first, then:
```powershell
ollama pull qwen3:4b
ollama pull phi4-mini
ollama pull llama3.2:3b
```

## Step 5: run the experiment

Use your own name in lowercase (for example `clau` or `val`). Run from the `oir-hub-ai` folder:

**Windows:**
```powershell
.venv\Scripts\python experiment\team_run.py --name clau
```
**Mac:**
```bash
.venv/bin/python experiment/team_run.py --name clau
```

This runs all methods (B0–M5) for all three models, one after another. The first time it also
downloads the 200 input files and two search models (about 3 GB).

**How long it takes** (on David's laptop with an RTX 3070 GPU, roughly):

| Model | With an NVIDIA GPU | Without a GPU (CPU only) |
|---|---|---|
| qwen3:4b | ~45 min | several hours |
| phi4-mini | ~30 min | several hours |
| llama3.2:3b | ~25 min | a few hours |

- **No NVIDIA GPU?** Run only one model first:
  `... team_run.py --name clau --models qwen3:4b`
- Keep the laptop **plugged in** and stop it from **sleeping** while it runs.
- If it stops halfway (error, closed lid), just run the same command again. Answers already
  made are saved and skipped.
- Don't run other heavy programs (games, video editing) at the same time. They change the speed numbers.

## If team_run.py stops with "STOP: ... not the team's files"

Before running, `team_run.py` checks that your 200 input files are exactly the team's (it compares
every file's title with `experiment/data/files_fingerprint.json`). If you had an older copy of the
project, or ran `scrape_oir.py` / `build_cases.py` yourself, some inputs differ and every result,
even the rule methods B0–B5, would be wrong. Fix it like this:

**Windows:**
```powershell
git pull
git checkout -- experiment/data
Remove-Item -Recurse -Force experiment\data\files
Remove-Item -Recurse -Force experiment\team_results\<your name>
.venv\Scripts\python experiment\team_run.py --name <your name>
```
**Mac:**
```bash
git pull
git checkout -- experiment/data
rm -rf experiment/data/files
rm -rf experiment/team_results/<your name>
.venv/bin/python experiment/team_run.py --name <your name>
```

The files are downloaded again. Answers that are still valid are reused from your cache, so it is
faster than the first time. **Never run `scrape_oir.py`, `build_cases.py` or `fetch_files.py` by
hand.** `team_run.py` does everything that is needed.

## Step 6: send your results (commit)

The script saves everything in **`experiment/team_results/<your name>/`**:

```
experiment/team_results/clau/
    hardware.json              your laptop: CPU, RAM, GPU, OS, Ollama version
    qwen3-4b/results.md        the full report for that model
    qwen3-4b/predictions.csv   every answer
    qwen3-4b/run_info.json     how many minutes it took
    phi4-mini/...
    llama3.2-3b/...
```

Commit **only your own folder**:
```powershell
git pull
git add experiment/team_results/clau
git commit -m "results: clau laptop"
git push
```

Each person has a different folder, so there are no conflicts. **Do not commit other files.**
If you changed something by accident, leave it out of `git add`.

No permission to push? Zip your `experiment/team_results/<your name>/` folder and send it to David.

## What you will see

When a model finishes, the screen shows the accuracy of each method, for example:

```
M5 type gate + LLM       macro-F1 0.631
```

Open `experiment/team_results/<your name>/qwen3-4b/results.md` to read the full report
(in VS Code: open it, then Ctrl+Shift+V). For reference, David's laptop got:

| Method (test, 120 cases) | qwen3:4b | phi4-mini | llama3.2:3b |
|---|---|---|---|
| B5 type gate + BM25 (no LLM) | 62.5% | 62.5% | 62.5% |
| M2 LLM + candidates | 64.2% | 47.5% | 40.8% |
| **M5 type gate + LLM** | **71.7%** | 59.2% | 52.5% |
| Median seconds per answer (M2) | 6.3 | 4.7 | 3.9 |

- **B0–B5 should be exactly the same** on every laptop. They don't use a language model.
- **M1–M5 should be the same or very close.** A few different answers are normal on a different GPU or Ollama version.
- **Speed will be different.** That's the point of the comparison.

---

## For David: making the conclusion

After everyone has pushed:
```powershell
git pull
.venv\Scripts\python experiment\team_compare.py
```
This writes **`experiment/team_results/SUMMARY.md`** with four tables:

| Table | What it shows | What to write in the report |
|---|---|---|
| 1 The laptops | CPU, RAM, GPU, OS of everyone | The hardware table in the experiment setup |
| 2 Accuracy | Every method on every laptop | Is accuracy the same everywhere? Then the result does not depend on one machine |
| 3 Speed | Seconds per answer, total minutes | The minimum hardware: is a GPU needed? Is a laptop without one still usable? |
| 4 Reproducibility | % identical answers vs David's laptop, with a McNemar test | E.g. "On 3 laptops, 97% of Qwen M5's answers were identical; no difference was significant" |
