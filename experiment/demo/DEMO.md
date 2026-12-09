# Admin demo

An announcement admin page built on the method of the report (**M5**: type gate + language model
with the top-5 candidates; the same code as `check_doc.py` and the experiment).

## Start it

1. Start **Ollama** (the app in the system tray, or `ollama serve`).
2. From the project folder (`oir-hub-ai`):

   ```powershell
   .venv/Scripts/python experiment/demo/demo_server.py
   ```

   It loads the announcements and the embedding model (about 20 seconds), then opens
   <http://localhost:8765>. Stop it with **Ctrl+C**.

Nothing to install. The test-set examples come from `experiment/data/files/` (run
`experiment/fetch_files.py` once if that folder is missing).

## The five steps

| Step | What the admin does |
|---|---|
| 1 Upload | pick the sample or a test case, or upload any PDF / Word / .txt / .md (dated today) |
| 2 Check | the system searches every earlier announcement and says UPDATE / NEW / REDUNDANT, which announcement is replaced, and why |
| 3 Confirm | "Is this correct?" — *Yes*, or *No* and choose the right status and the replaced announcement |
| 4 Write | the language model drafts the announcement from the document, in 繁體中文, English, or both (one tab each); the admin edits it |
| 5 Publish | the announcement is added; for UPDATE the old one is marked **replaced** |

The **Language model** menu at the top is used for both checking and writing.
The **Announcement board** tab shows what changed (published / replaced), the latest announcements
and a search box; click an announcement to read it. *Undo last publish* and *Reset demo* take changes back.

Changes go to `experiment/data/demo_kb_changes.jsonl`, uploads to `experiment/data/demo_uploads/`
(both git-ignored). The scraped announcements are never edited.

## Suggested demo (about 5 minutes)

1. Open the **Announcement board**, search 天普: the 2026 info session is *Current*.
2. **New announcement** → pick the sample *2027天普大學雙聯學位說明會* (made up for the demo, dated
   today) → *Check*. The system finds the 2026 session and says UPDATE.
3. Click *Yes, this is correct* → *Write a draft* → the model writes the announcement; fix anything.
4. *Publish* → *See it on the board*: the 2027 announcement is new, the 2026 one is struck through
   as *replaced*.
5. Show a test case with our answer key, e.g. 大連理工大學錄取結果: the type gate says NEW,
   the best rule method (B4) was wrong. Use *No, let me correct it* to show the admin can override.
6. Numbers: Qwen3-4B M5 is exactly correct in 71.7% of the 120 test cases (best rule method
   62.5%), about 6 s per document on an 8 GB laptop GPU.

**Before presenting:** run one check with *Ask the model again* ticked; the first call loads the model
into the GPU (about 15 s). Also write one draft beforehand, to see how long your model takes.
