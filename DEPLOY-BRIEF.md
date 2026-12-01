# Deploy Brief — RAG Document Intelligence (for the browser agent)

Goal: create the GitHub repo and deploy it live on **Render free tier**,
₹0. Do not claim a live URL until the live-test checklist below passes.

## 1. GitHub repo

- **Repo name:** `rag-doc-intelligence`
- **Owner:** `yadavshruti6` (Shruti Yadav)
- **Visibility:** Public
- **Description:** `Upload a PDF and ask questions about it — RAG document Q&A with page citations. FastAPI + TF-IDF retrieval, extractive answers by default, optional free Gemini generation.`
- **Topics:** `rag` `fastapi` `python` `document-qa` `pdf` `tf-idf` `gemini` `llm` `ai-ml`
- **License:** MIT (the `LICENSE` file in this tree — original copyright
  (c) 2026 Shree sharma; do not replace it).
- **Do NOT upload:** `.venv/`, `__pycache__/`, `.pytest_cache/`, `.env`.
  The tree below is the upload-ready set (**31 files**).

## 2. File upload batches (GitHub web UI, ≤18 files per batch)

**Batch 1 — root + config (9 files):**
`README.md`, `LICENSE`, `ATTRIBUTION.md`, `DEPLOY-BRIEF.md`,
`INTERVIEW-NOTES.md`, `TEST-REPORT.md`, `requirements.txt`,
`.env.example`, `.gitignore`.

**Batch 2 — app (9 files):**
`app/__init__.py`, `app/main.py`, `app/config.py`, `app/chunking.py`,
`app/pdf_loader.py`, `app/retrieval.py`, `app/answering.py`,
`app/gemini.py`, `app/store.py`.

**Batch 3 — frontend + tests + scripts + docs (13 files):**
`static/index.html`, `static/styles.css`, `static/app.js`,
`tests/__init__.py`, `tests/conftest.py`, `tests/test_api.py`,
`tests/test_chunking.py`, `tests/test_retrieval.py`,
`scripts/make_sample_pdf.py`, `scripts/pdf_writer.py`,
`sample_docs/sample-rag-guide.pdf`,
`docs/research.md`, `docs/demo-video-script.md`

Count check before uploading: the local tree (excluding `.venv`,
`__pycache__`, `.pytest_cache`) must list **31 files**.

## 3. Render service setup

Render dashboard → New → **Web Service** → connect the
`yadavshruti6/rag-doc-intelligence` repo.

| Setting | Value |
|---|---|
| Name | `rag-doc-intelligence` |
| Region | Singapore (closest to India) — any region is fine |
| Branch | `main` |
| Runtime | Python 3 |
| Build command | `pip install -r requirements.txt` |
| Start command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Plan | **Free** (512 MB RAM, spins down after inactivity — first load after idle takes ~30–60 s; that is normal) |
| Environment variables | None required. Optional: `GOOGLE_API_KEY` = Shruti's free Gemini key (only if she provides it — never invent one). Leave unset for extractive mode. |

Notes for the deployer:
- Do **not** set a `PORT` variable — Render injects `$PORT` itself.
- `requirements.txt` includes pytest/httpx (dev deps) — harmless on
  Render; do not remove them at deploy time (tests are part of the repo).
- The first build takes several minutes (scikit-learn wheel). If the
  build fails on memory, retry once before reporting — do not switch to a
  paid plan.

## 4. Live-test checklist (do all of these on the live URL)

1. `GET <live-url>/health` → `{"status":"ok", ... "document_loaded":false}`.
2. Open `<live-url>/` in a browser → UI loads, mode badge reads
   "extractive (free, no key needed)" (unless a Gemini key was set).
3. Upload `sample_docs/sample-rag-guide.pdf` → response shows
   `pages: 3, chunks: 3`.
4. Ask "What is retrieval-augmented generation?" → `found: true`,
   answer quotes the document, first citation `page: 1`.
5. Ask "How does chunking work in this system?" → citation `page: 2`.
6. Ask "What is the capital of Mars?" → `found: false` with the
   "couldn't find" message (refusal, not invention).
7. Upload a `.txt` file → HTTP 400 "Only PDF files are accepted."
8. Record the live URL + the time each check passed, and report it back
   with screenshots for the README/demo video. Only then may the README's
   "Live demo" line be updated with the real URL.

## 5. If something fails

- **Build fails / out of memory:** report the exact Render log lines;
  do not upgrade the plan without Shruti's approval.
- **App crashes on upload:** check the Render logs for the traceback;
  the most likely cause is a PDF the app rejects (scanned/empty) — that
  is intended behaviour, not a crash.
- **Gemini answers fail:** if a key was set and generation errors, the
  app falls back to extractive — verify the fallback works and report it.
