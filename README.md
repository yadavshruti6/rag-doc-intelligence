# RAG Document Intelligence 📄

Upload a PDF, ask questions about it, and get answers **quoted from the
document — with page citations**.

Built by **Shruti Yadav** (B.Tech ECE, IIIT Kota, 2027) as a customisation
of an existing open-source RAG project — see
[Attribution](#attribution--original-source) and `ATTRIBUTION.md`.
Shruti is the customiser, not the original author.

> **Live demo:** _not deployed yet — see `DEPLOY-BRIEF.md` for the exact
> Render steps. No live URL is claimed here._

## Features

- **PDF upload** — PDF only, up to 10 MB / 100 pages, with clear errors for
  non-PDFs, empty files, oversized files and scanned (image-only) PDFs.
- **Page-aware chunking** — ~800-character chunks with 150-character
  overlap; every chunk remembers its page number.
- **TF-IDF retrieval** — scikit-learn TF-IDF vectors + cosine similarity,
  top-3 chunks, in memory. No paid vector database, no model downloads.
- **Answers with citations** — every answer lists its source chunks with
  page number, relevance score and excerpt.
- **Two answer modes**
  - **Extractive (default, free, no key needed):** quotes the best
    sentences from the document, so it cannot invent facts.
  - **Generative (optional):** if `GOOGLE_API_KEY` is set (free Gemini
    tier), Gemini paraphrases the same retrieved context; any failure
    falls back to extractive.
- **Honest refusal** — if nothing in the document matches well enough,
  the app says so instead of guessing.
- **Single-service web app** — FastAPI backend + responsive static
  frontend served by the same process; deploys as one Render free service.
- **Tests** — 21 pytest tests covering chunking, retrieval ranking and
  the API, including error cases.

## Tech stack

Python 3.12 · FastAPI · Uvicorn · pypdf · scikit-learn (TF-IDF) · NumPy ·
plain HTML/CSS/JS frontend · pytest. **No torch, no sentence-transformers,
no FAISS/Chroma** — a deliberate choice for the Render free tier (512 MB).

## Architecture

```
Upload PDF ──► pypdf extract (page by page)
        ──► chunk (800 chars, 150 overlap, keep page no.)
        ──► TF-IDF vectorise chunks (in-memory matrix)
Question ──► TF-IDF vectorise question ──► cosine similarity ──► top-3 chunks
        ──► extractive answer (quote best sentences + page citations)
              └─► optional: Gemini paraphrase of the same context
```

The "vector store" is an in-memory NumPy/scikit-learn matrix. That is
documented honestly everywhere in this repo — no Chroma/pinecone claims.
Restarting the service clears the index; re-upload the PDF.

## Install & run locally

```bash
git clone https://github.com/yadavshruti6/rag-doc-intelligence.git
cd rag-doc-intelligence
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
# Open http://127.0.0.1:8000
```

## Environment setup

```bash
cp .env.example .env
```

| Variable | Required? | Notes |
|---|---|---|
| `GOOGLE_API_KEY` | No | Free Gemini key from https://aistudio.google.com/apikey — enables generative answers. Without it the app is fully functional in extractive mode. |
| `GEMINI_MODEL` | No | Default `gemini-2.0-flash`. |
| `MAX_FILE_SIZE_MB` / `MAX_PAGES` / `CHUNK_SIZE` / `CHUNK_OVERLAP` / `TOP_K` / `MIN_SCORE` | No | Defaults 10 / 100 / 800 / 150 / 3 / 0.08. |

Never commit a real `.env` or a real key.

## API

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Web UI |
| `GET` | `/health`, `/api/status` | Service + index status |
| `POST` | `/api/upload` | Multipart PDF upload; returns pages/chunks/characters |
| `POST` | `/api/ask` | `{"question": "...", "top_k": 3}` → answer + citations |
| `POST` | `/api/clear` | Clear the in-memory index |

Interactive docs: `/docs` (Swagger UI) when the server is running.

Try it with the sample document:

```bash
curl -F "file=@sample_docs/sample-rag-guide.pdf" http://127.0.0.1:8000/api/upload
curl -X POST http://127.0.0.1:8000/api/ask -H "Content-Type: application/json" \
  -d '{"question": "What is retrieval-augmented generation?"}'
```

## Testing

```bash
python -m pytest -v
```

21 tests, all passing locally on 1 Dec 2026 (see `TEST-REPORT.md` for the
exact commands and live-server results). The generative Gemini path is
**not** tested live — no key was used — and is marked as such.

## Deployment

One Render **free** web service — see `DEPLOY-BRIEF.md` for the exact
steps (build command, start command, env vars, live-test checklist).

## Limitations (read before the interview)

- **Lexical retrieval:** TF-IDF matches words, not meanings — "car" will
  not match "automobile". Semantic embeddings are the natural upgrade.
- **One document at a time, in memory:** a new upload replaces the old
  one; a restart clears the index.
- **No OCR:** scanned/image-only PDFs are rejected with a clear message.
- **Extractive answers are short:** they quote 1–3 sentences plus one
  supporting sentence each. That is by design — no invention.
- **Generative mode needs Shruti's free Gemini key** and has not been
  verified live (no key was available during testing).

## Attribution — original source

Customised from **PDF Knowledge Assistant** by **Shree Sharma**
(https://github.com/Shree-64bits/PDF-RAG-Chatbot, MIT License, see
`LICENSE`). The original was a Jupyter-notebook RAG pipeline (PDF →
chunk → retrieve → Gemini → page citations); this repo rebuilds that
pipeline as a deployable FastAPI service with a free extractive mode,
validation, tests and a frontend. Full details: `ATTRIBUTION.md` and
`docs/research.md` (candidate comparison — 12 repos evaluated).

## License

MIT License — see `LICENSE` (original copyright (c) 2026 Shree sharma).

## Author

Shruti Yadav — B.Tech ECE, IIIT Kota (2027) · GitHub
https://github.com/yadavshruti6 · shrutiyadav7861@gmail.com
