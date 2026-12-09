"""Admin demo: upload a document, let the system classify it against every OIR announcement,
confirm or correct the decision, let a language model draft the announcement, and publish it -
the announcement board then shows it, and the announcement it replaces is marked as replaced.

    .venv/Scripts/python experiment/demo/demo_server.py          # then open http://localhost:8765

Needs Ollama running with qwen3:4b (phi4-mini and llama3.2:3b can be picked in the page).
The classification is the M5 setting of the report (type gate + language model with the top-5
candidates) and uses the same code as check_doc.py and the experiment (core/).

The demo keeps its own change log (data/demo_kb_changes.jsonl), so publishing in the page never
touches the scraped announcements or the library of check_doc.py; "Reset demo" deletes that log.
Only the Python standard library is used for the web server: nothing to install.
"""

import datetime as dt
import hashlib
import json
import os
import re
import sys
import threading
import time
import traceback
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))  # experiment/ -> import core, check_doc

import numpy as np
import requests

from core import corpus as C
from core import methods as M
import check_doc

PORT = int(os.environ.get("DEMO_PORT", 8765))
C.KB_LOG = C.DATA / "demo_kb_changes.jsonl"   # the demo's own library changes
UPLOADS = C.DATA / "demo_uploads"
SAMPLES = HERE / "samples"
EXAMPLES = json.loads((HERE / "examples.json").read_text(encoding="utf-8"))
MODELS = ["qwen3:4b", "phi4-mini", "llama3.2:3b"]
OLLAMA_CHAT = "http://localhost:11434/api/chat"

lock = threading.Lock()          # one model call at a time: the GPU runs one anyway
state = {"lib": None, "checks": {}}


# ------------------------------------------------------------------ the embedding model, kept loaded
# core.corpus loads e5 for every call (fine for a batch run, 5-10 s per call in a demo). Here it is
# loaded once, on the CPU, so the GPU stays free for the language model.
_e5 = None


def _encode_kept(texts, prefix):
    global _e5
    if _e5 is None:
        from sentence_transformers import SentenceTransformer
        _e5 = SentenceTransformer(C.EMBED_MODEL, device="cpu")
    return _e5.encode([f"{prefix}: {t[:C.EMBED_CHARS]}" for t in texts], normalize_embeddings=True)


C._encode = _encode_kept


def library(reload=False):
    if reload or state["lib"] is None:
        state["lib"] = C.Library.load(with_changes=True)
    return state["lib"]


def ollama_status():
    try:
        tags = requests.get("http://localhost:11434/api/tags", timeout=2).json()
        names = [m["name"] for m in tags.get("models", [])]
        have = [m for m in MODELS if any(n == m or n == m + ":latest" for n in names)]
        return {"running": True, "models": have}
    except Exception:
        return {"running": False, "models": []}


def resolve_file(rel):
    """A path the page may name: an example (data/files), an upload (data/demo_uploads) or a sample."""
    base, rel = (SAMPLES, rel[len("samples/"):]) if rel.startswith("samples/") else (C.DATA, rel)
    path = (base / rel).resolve()
    if base.resolve() not in path.parents or not path.exists():
        raise ValueError("Unknown file.")
    return path


def samples():
    out = []
    for p in sorted(SAMPLES.glob("*")):
        if p.suffix.lower() in (".pdf", ".docx", ".odt", ".txt", ".md"):
            out.append({"file": f"samples/{p.name}", "name": p.stem, "date": dt.date.today().isoformat(),
                        "why": "Made up for this demo: next year's edition of a real announcement"})
    return out


# ------------------------------------------------------------------ step 2: check the document

def doc_view(d, sig, cands, target):
    did = d["doc_id"]
    return {
        "doc_id": did, "title": d["title"], "date": d["date"], "url": d.get("url", ""),
        "cand": f"C{cands.index(did) + 1}" if did in cands else "",
        "meaning": round(sig["cos"][did], 3), "words": round(sig["bm25"][did], 3),
        "title_sim": round(sig["title_sim"].get(did, 0.0), 3),
        "published": d.get("source") == "admin", "is_target": did == target,
    }


def check(path, date, model, fresh):
    title, text = C.read_file(path)
    if not text:
        raise ValueError("No readable text in this file (a scanned PDF has no text layer).")
    query = {"title": title, "text": text, "date": date}
    lib = library()
    case = {"case_id": "input", "query": query}
    sig = M.signals([case], lib, rerank=False, cache_name=None)["input"]
    if not sig.get("kb_size"):
        raise ValueError(f"No announcements dated before {date} to compare with.")

    M.LLM_MODEL = model
    gate = M.TypeGate("M5 type gate + LLM", M.LLM("M2 LLM + candidates"))
    saved = None
    if fresh:  # hide the saved answers so the model is really asked again
        saved, M._llm_cache = M._llm_cache, {}
    lines_before = sum(1 for _ in M.LLM_CACHE.open(encoding="utf-8")) if M.LLM_CACHE.exists() else 0
    try:
        label, target, info = gate.predict(case, sig)
    finally:
        if fresh:
            new = M._llm_cache
            M._llm_cache = saved
            if saved is not None:
                saved.update(new)
    lines_after = sum(1 for _ in M.LLM_CACHE.open(encoding="utf-8")) if M.LLM_CACHE.exists() else 0
    if "error" in info:
        raise RuntimeError(f"The language model did not answer ({info['error']}). Is Ollama running "
                           f"and is {model} pulled?")

    cands = sig["by_cos"][:M.TOP_LLM]
    related = check_doc.related(sig, lib)
    for d in [target] + cands:   # everything the admin may pick as the replaced announcement
        if d and all(r["doc_id"] != d for r in related):
            related.append(lib.docs[lib.index[d]])
    gated_word = None
    if info.get("gated"):
        m = M.NEW_TYPES.search(title)
        gated_word = m.group(0) if m else None
    cid = hashlib.md5(f"{date}|{title}|{text}|{time.time()}".encode()).hexdigest()[:10]
    state["checks"][cid] = {"query": query, "file": path.name, "label": label, "target": target}
    return {
        "check_id": cid, "model": model,
        "doc": {"title": title, "date": date, "chars": len(text), "preview": text[:700], "file": path.name},
        "kb_size": sig["kb_size"],
        "decision": label, "target": target,
        "gated": bool(info.get("gated")), "gated_word": gated_word,
        "rationale": info.get("rationale"), "confidence": info.get("confidence"),
        "latency_s": info.get("latency_s"),
        "from_saved": not info.get("gated") and lines_after == lines_before,
        "related": [doc_view(d, sig, cands, target) for d in related],
    }


# ------------------------------------------------------------------ step 4: write the announcement

def draft_messages(c, decision, target, lang):
    lib = library()
    q = c["query"]
    old = lib.docs[lib.index[target]] if target and target in lib.index else None
    if lang == "en":
        style = ("Write in English. title: one line starting with \"Announcement | \". "
                 "Facts as lines such as \"Deadline: ...\", \"Place: ...\". Years like 115年 are Taiwan (Minguo) "
                 "years: add 1911, so 115年 is 2026 - never write \"115th\".")
    else:
        style = ("Write in Traditional Chinese (繁體中文, Taiwan usage), even when the document is in English. "
                 "title: one line starting with \"公告║\". Facts as lines such as \"申請期限：...\", \"地點：...\".")
    system = (
        "You write announcements for the Office of International Relations (國際教育合作處) of Tunghai "
        "University (東海大學), to be posted on its website for students.\n"
        "Answer with JSON only: {\"title\": \"...\", \"lines\": [\"...\", \"...\"]}. \"lines\" is the body, "
        "one string per line, with \"\" for the empty line between paragraphs. Put the finished announcement "
        "in it directly: no planning, no notes, no explanation of what you are doing.\n"
        + style + "\n"
        "lines (the body): two to four short paragraphs - what it is and who can apply, then the important "
        "facts one per line (dates or deadline, place, number of places, eligibility, how to apply, contact - "
        "only those the document gives), then one closing line that refers to the attached document for "
        "details. At most about 15 lines: summarize, do not copy the document.\n"
        "Use ONLY facts from the document. Never invent dates, amounts, places, links or contacts; if a "
        "fact is missing, leave it out. Plain text inside the JSON strings: no Markdown, no ** or #."
    )
    user = f"DOCUMENT (file: {c['file']}, dated {q['date']})\ntitle: {q['title']}\n{q['text'][:3500]}"
    if decision == "UPDATE" and old:
        user += (f"\n\nThis announcement REPLACES the earlier one below. Follow its style and say briefly "
                 f"what is new (for example the year, the dates or the deadline).\n"
                 f"EARLIER ANNOUNCEMENT ({old['date']})\ntitle: {old['title']}\n{old['text'][:1500]}")
    else:
        ref = next((d for d in sorted(lib.docs, key=lambda d: d["date"], reverse=True)
                    if d.get("source") != "admin" and len(d["text"]) > 150), None)
        if ref:
            user += (f"\n\nThis is a NEW announcement. For the style only (not the content), here is a "
                     f"recent announcement of the office:\ntitle: {ref['title']}\n{ref['text'][:800]}")
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


# The body is a list of one-line strings: small models (llama3.2) cannot write a multi-line text
# inside one JSON string - they close it empty and write the text outside.
DRAFT_SCHEMA = {"type": "object", "properties": {"title": {"type": "string"},
                                                 "lines": {"type": "array", "items": {"type": "string"}}},
                "required": ["title", "lines"]}
_JSTR = r'"((?:[^"\\]|\\.)*)"?'   # a JSON string, possibly not closed yet


def _unjson(s):
    s = re.sub(r"\\u[0-9a-fA-F]{0,3}$|\\$", "", s)   # drop an escape cut in half
    try:
        return json.loads(f'"{s}"')
    except ValueError:
        return s.replace("\\n", "\n").replace('\\"', '"')


def _partial_draft(raw):
    """Title and body lines of a {"title", "lines"} object that is still being written."""
    m = re.search(r'"title"\s*:\s*' + _JSTR, raw, re.S)
    title = _unjson(m.group(1)) if m else ""
    m = re.search(r'"lines"\s*:\s*\[', raw)
    lines = [_unjson(x) for x in re.findall(_JSTR, raw[m.end():], re.S)] if m else []
    return title, lines


def _body(title, lines):
    lines = [re.sub(r"\*\*|^#+\s*", "", x).rstrip() for x in lines
             if not re.fullmatch(r"\s*[\]\}\[\{,]+\s*", x)]   # stray JSON brackets
    if lines and lines[0].strip() == title.strip():   # some models repeat the title as the first line
        lines = lines[1:]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def _clean_title(t):
    t = re.sub(r"[*#`]+", "", t).strip()
    return t.splitlines()[0].strip() if t else t


def stream_draft(handler, c, decision, target, lang, model):
    """Streams the draft to the page as lines of JSON: {"title": ..., "body": ...} so far, then done.
    The model is held to the {title, lines} schema, so it cannot put its planning in front of the
    announcement (Qwen3 did that when it was asked for plain text)."""
    req = {"model": model, "stream": True, "messages": draft_messages(c, decision, target, lang),
           "format": DRAFT_SCHEMA,
           "options": {"temperature": 0.3, "seed": 0, "num_ctx": 8192, "num_predict": 1200}}
    if model not in M._no_think:
        req["think"] = False
    r = requests.post(OLLAMA_CHAT, json=req, stream=True, timeout=300)
    if r.status_code == 400 and "think" in r.text.lower():
        M._no_think.add(model)
        del req["think"]
        r = requests.post(OLLAMA_CHAT, json=req, stream=True, timeout=300)
    r.raise_for_status()
    handler.send_response(200)
    handler.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    raw = ""
    send = lambda obj: (handler.wfile.write((json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8")),
                        handler.wfile.flush())
    for line in r.iter_lines():
        if not line:
            continue
        part = json.loads(line)
        piece = part.get("message", {}).get("content", "")
        if piece:
            raw += piece
            title, lines = _partial_draft(raw)
            send({"title": _clean_title(title), "body": _body(title, lines)})
        if part.get("done"):
            break
    try:
        final = json.loads(raw)
        title, lines = str(final.get("title", "")), [str(x) for x in final.get("lines", [])]
    except ValueError:   # cut off by the length limit: keep what arrived
        title, lines = _partial_draft(raw)
    send({"title": _clean_title(title), "body": _body(title, lines), "done": True})


# ------------------------------------------------------------------ step 5: publish

def publish(c, decision, target, versions):
    """versions: {"zh": {"title", "body"}, "en": {...}} - one or both languages of one announcement."""
    lib = library()
    q = c["query"]
    batch = dt.datetime.now().isoformat(timespec="seconds")
    main = versions.get("zh") or versions["en"]
    title = main["title"]
    doc_id = "pub-" + hashlib.md5(f"{batch}|{json.dumps(versions, ensure_ascii=False)}".encode()).hexdigest()[:6]
    # Retrieval sees every language of the announcement and its attachment, like a real bulletin.
    bodies = "\n\n".join(f"{v['title']}\n{v['body']}" for v in versions.values())
    text = f"{bodies}\n\n【附件 {c['file']}】\n{q['text'][:4000]}"
    vector = C._encode([f"{title}\n{text}"], "passage")[0]
    doc = {"doc_id": doc_id, "source": "admin", "title": title, "date": q["date"], "text": text,
           "versions": versions, "url": "", "attachments": [c["file"]], "links": [], "decision": decision}
    events = [{"action": "add", "batch": batch, "doc": doc, "vector": np.round(vector, 6).tolist()}]
    if decision == "UPDATE" and target:
        events.append({"action": "replace", "batch": batch, "target": target, "by": doc_id})
    check_doc.log_events(events)
    library(reload=True)
    return doc_id


def history():
    log = check_doc.read_log()
    undone = {e["batch"] for e in log if e["action"] == "undo"}
    lib = library()
    out = []
    for e in log:
        if e["action"] == "undo" or e["batch"] in undone:
            continue
        if e["action"] == "add":
            out.append({"batch": e["batch"], "action": "PUBLISHED", "doc_id": e["doc"]["doc_id"],
                        "title": e["doc"]["title"]})
        elif e["action"] == "replace":
            t = lib.docs[lib.index[e["target"]]] if e["target"] in lib.index else {"title": ""}
            out.append({"batch": e["batch"], "action": "REPLACED", "doc_id": e["target"],
                        "title": t["title"], "by": e["by"]})
    return out


def board(q="", limit=40):
    lib = library()
    by_id = {d["doc_id"]: d for d in lib.docs}
    row = lambda d: {"doc_id": d["doc_id"], "title": d["title"], "date": d["date"], "url": d.get("url", ""),
                     "published": d.get("source") == "admin", "decision": d.get("decision"),
                     "langs": list(d.get("versions", {})),
                     "replaced_by": d.get("replaced_by"),
                     "replaced_by_title": by_id[d["replaced_by"]]["title"] if d.get("replaced_by") in by_id else None}
    docs = [d for d in lib.docs if not q or q.lower() in d["title"].lower()]
    docs.sort(key=lambda d: (d["date"], d["doc_id"]), reverse=True)
    changed = [d for d in docs if d.get("source") == "admin" or d.get("replaced_by")]
    return {"changed": [row(d) for d in changed], "latest": [row(d) for d in docs[:limit]],
            "total": len(lib.docs), "current": sum(1 for d in lib.docs if not d.get("replaced_by"))}


def doc_full(doc_id):
    lib = library()
    if doc_id not in lib.index:
        raise ValueError("Unknown announcement.")
    d = lib.docs[lib.index[doc_id]]
    by = d.get("replaced_by")
    return {"doc_id": doc_id, "title": d["title"], "date": d["date"], "url": d.get("url", ""),
            "text": d["text"], "versions": d.get("versions"), "attachments": d.get("attachments", []),
            "published": d.get("source") == "admin", "replaced_by": by,
            "replaced_by_title": lib.docs[lib.index[by]]["title"] if by in lib.index else None}


# ------------------------------------------------------------------ web server

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n else b""

    def do_GET(self):
        try:
            u = urlparse(self.path)
            qs = {k: v[0] for k, v in parse_qs(u.query).items()}
            if u.path in ("/", "/index.html"):
                return self.send(200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
            if u.path == "/api/status":
                return self.send(200, {"ollama": ollama_status(), "kb": len(library().docs),
                                       "examples": EXAMPLES, "samples": samples(), "models": MODELS,
                                       "today": dt.date.today().isoformat()})
            if u.path == "/api/history":
                return self.send(200, history())
            if u.path == "/api/board":
                return self.send(200, board(qs.get("q", "")))
            if u.path == "/api/doc":
                return self.send(200, doc_full(qs.get("id", "")))
            self.send(404, {"error": "not found"})
        except ValueError as e:
            self.send(400, {"error": str(e)})

    def do_POST(self):
        try:
            if self.path == "/api/upload":
                name = Path(unquote(self.headers.get("X-Filename", "upload.txt"))).name
                if Path(name).suffix.lower() not in (".pdf", ".docx", ".odt", ".txt", ".md"):
                    return self.send(400, {"error": "Use a PDF, .docx, .odt, .txt or .md file."})
                data = self.body()
                folder = UPLOADS / hashlib.md5(data).hexdigest()[:10]
                folder.mkdir(parents=True, exist_ok=True)
                (folder / name).write_bytes(data)
                return self.send(200, {"file": str((folder / name).relative_to(C.DATA)).replace("\\", "/")})

            req = json.loads(self.body() or b"{}")
            model = req.get("model") if req.get("model") in MODELS else "qwen3:4b"
            if self.path == "/api/check":
                path = resolve_file(req["file"])
                date = req.get("date") or dt.date.today().isoformat()
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
                    return self.send(400, {"error": "Date must look like 2025-02-18."})
                with lock:
                    return self.send(200, check(path, date, model, bool(req.get("fresh"))))

            c = state["checks"].get(req.get("check_id")) if "check_id" in req else None
            decision = req.get("decision")
            target = req.get("target") if decision in ("UPDATE", "REDUNDANT") else None
            if self.path in ("/api/draft", "/api/publish"):
                if not c:
                    return self.send(400, {"error": "Check a document first."})
                if decision not in ("UPDATE", "NEW", "REDUNDANT"):
                    return self.send(400, {"error": "Choose UPDATE, NEW or REDUNDANT."})
                if decision == "UPDATE" and (not target or target not in library().index):
                    return self.send(400, {"error": "Choose the announcement this one replaces."})

            if self.path == "/api/draft":
                with lock:
                    return stream_draft(self, c, decision, target, req.get("lang", "zh"), model)

            if self.path == "/api/publish":
                if decision == "REDUNDANT":
                    return self.send(400, {"error": "A REDUNDANT document is not published."})
                versions = {}
                for lang, name in (("zh", "Chinese"), ("en", "English")):
                    v = (req.get("versions") or {}).get(lang) or {}
                    t, b = (v.get("title") or "").strip(), (v.get("body") or "").strip()
                    if t and b:
                        versions[lang] = {"title": t, "body": b}
                    elif t or b:
                        return self.send(400, {"error": f"The {name} version needs both a title and a text."})
                if not versions:
                    return self.send(400, {"error": "Write the announcement first (Chinese, English or both)."})
                with lock:
                    doc_id = publish(c, decision, target, versions)
                return self.send(200, {"doc_id": doc_id, "history": history()})

            if self.path == "/api/undo":
                with lock:
                    check_doc.undo()
                    library(reload=True)
                return self.send(200, {"history": history()})

            if self.path == "/api/reset":
                with lock:
                    if C.KB_LOG.exists():
                        C.KB_LOG.unlink()
                    library(reload=True)
                return self.send(200, {"history": []})
            self.send(404, {"error": "not found"})
        except (ValueError, RuntimeError) as e:
            self.send(400, {"error": str(e)})
        except requests.RequestException as e:
            self.send(502, {"error": f"Ollama did not answer ({e}). Is it running?"})
        except Exception as e:
            traceback.print_exc()
            self.send(500, {"error": f"{type(e).__name__}: {e}"})


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    print("Loading the announcements and the embedding model (about 20 seconds)...")
    lib = library()
    _encode_kept(["warm up"], "query")
    st = ollama_status()
    print(f"  {len(lib.docs)} announcements in the library")
    print(f"  Ollama: {'running, models ' + ', '.join(st['models']) if st['running'] else 'NOT RUNNING - start Ollama first'}")
    url = f"http://localhost:{PORT}"
    print(f"\nDemo ready: {url}   (Ctrl+C to stop)")
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
