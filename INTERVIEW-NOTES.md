# Interview Notes — RAG Document Intelligence

What Shruti must be able to explain, in her own words. Read this before
any Galaxy interview / demo. Do not memorise it word-for-word — understand
each point well enough to say it differently.

## The 30-second pitch

"I built a document Q&A app: you upload a PDF, ask a question in plain
English, and it answers by quoting the document, with the page number for
every claim. It works with no API key at all, and if you add a free Gemini
key it can also paraphrase the answer. I customised it from an MIT-licensed
open-source RAG notebook and turned it into a deployable FastAPI service."

## Architecture (draw this on a whiteboard if asked)

```
PDF upload → pypdf text extraction (page by page)
         → chunking (800 chars, 150 overlap, page kept per chunk)
         → TF-IDF vectorisation of chunks (in-memory matrix)
Question → TF-IDF vectorisation → cosine similarity → top-3 chunks
         → extractive answer: best sentences quoted + page citations
              └─ optional Gemini: paraphrase the same context
```

## TF-IDF retrieval — the core idea

- **TF** (term frequency): how often a word appears in this chunk.
- **IDF** (inverse document frequency): how rare the word is across all
  chunks. A word like "the" appears everywhere, so it tells you nothing;
  "retrieval" appears in few chunks, so it is discriminative.
- TF-IDF weight = TF × IDF. Each chunk becomes a vector of these weights
  (1–2 word phrases included, English stop-words removed, sublinear TF).
- The question is vectorised the same way. **Cosine similarity** (angle
  between the two vectors, 0–1) ranks the chunks. Highest score wins.
- Threshold: below 0.08 the app refuses — it would rather say "not found"
  than invent an answer.

## Chunking — why 800 / 150?

- Too big a chunk and retrieval returns mostly irrelevant text; too small
  and a sentence loses its context.
- 800 characters ≈ a short paragraph. 150 characters of overlap means a
  sentence split across a boundary is not lost.
- Sentences are never split mid-sentence unless one sentence alone is
  longer than 800 characters (then it is hard-split).
- Each chunk stores its **page number** — that is what makes citations
  possible. (This is also why the sample PDF's headings, which are
  questions, are skipped as evidence: only declarative sentences are
  quoted.)

## Extractive vs generative — why both?

- **Extractive (default):** quote sentences that are actually in the
  document. It *cannot* hallucinate a fact that is not in the text. The
  cost: answers are short (1–3 quoted sentences + one supporting sentence
  each) and phrasing is the document's, not the model's.
- **Generative (Gemini, optional):** the same retrieved chunks are sent to
  Gemini with the instruction "answer using ONLY this context". It writes
  fluent, paraphrased answers — but it needs a free API key, costs latency,
  and can still paraphrase badly. Any error falls back to extractive.
- Interview line: *"I chose extractive as the default because for document
  Q&A, a short true answer beats a fluent invented one."*

## Why TF-IDF instead of embeddings / FAISS / Chroma?

- Honest answer: **the Render free tier has 512 MB RAM**. Sentence
  Transformers + torch + FAISS need far more and take minutes to download
  models at startup. TF-IDF needs no downloads, starts instantly, and is
  fully explainable.
- Trade-off to state openly: TF-IDF is **lexical, not semantic** — "car"
  will not match "automobile", and paraphrased questions score lower.
  The upgrade path is Gemini embeddings (or a small embedding model) +
  FAISS/Chroma, with the retriever behind the same interface.

## What I changed from the original (Shree Sharma's notebook)

- Notebook → FastAPI service + static frontend, one Render service.
- Sentence Transformers + FAISS → TF-IDF (light, free, deployable).
- Gradio UI → plain HTML/JS UI with loading states, citations, mode badge.
- Added: validation (PDF-only, 10 MB, 100 pages, scanned-PDF rejection),
  refusal case, 21 pytest tests, sample PDF, deploy brief.
- Kept: the pipeline design (extract → chunk with overlap → retrieve →
  Gemini → cite pages) and the MIT license + attribution.

## Limitations — say these before the interviewer finds them

1. One document at a time; a new upload replaces the old one.
2. In-memory index — a restart clears it (re-upload).
3. No OCR — scanned PDFs are rejected.
4. No conversation memory — each question is independent.
5. Generative mode not verified live (no key was used in testing).

## Likely follow-up questions

- *"How would you scale this?"* → Persistent vector store (Chroma on
  disk / pgvector), multi-document collections, background ingestion
  queue, caching, auth, rate limits.
- *"How would you evaluate retrieval?"* → A small labelled eval set
  (question → expected page), measure recall@3 / MRR; the current
  MIN_SCORE (0.08) was tuned on the 3-page sample doc, not on a benchmark.
- *"Why not use LangChain?"* → The pipeline is small enough to write
  explicitly, which makes it explainable and debuggable; LangChain would
  add abstraction without adding capability here. (The original used
  LangChain concepts; the rebuild keeps the ideas, not the dependency.)
