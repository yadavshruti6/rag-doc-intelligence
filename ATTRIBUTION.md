# Attribution — original source

This project is a **customisation of an existing open-source project**, not
an original invention. Shruti Yadav is the customiser, not the original
author.

- **Original project:** PDF Knowledge Assistant (repo name at clone time:
  `PDF-RAG-Chatbot`), by **Shree Sharma**
- **Original repo:** https://github.com/Shree-64bits/PDF-RAG-Chatbot
- **Original license:** MIT License — see `LICENSE` in this repo
  (Copyright (c) 2026 Shree sharma). The MIT license permits use, copying,
  modification, distribution and sublicensing provided this copyright and
  permission notice are kept — which is done here.
- **What the original contained (verified 1 Dec 2026, commit
  `532c6496493b57fccaf3335b14d7fed8fa9f163f`):** a Jupyter notebook
  (`Main.ipynb`) implementing the RAG pipeline, a sample `LangChain.pdf`,
  screenshots, and a README. It had **no deployable web app, no API, no
  tests and no deployment config** — it ran as a notebook with Gradio.
- **What the original pipeline contributed (kept, and credited):** the
  end-to-end design — upload PDF → extract text with a PDF library →
  split into overlapping chunks → embed/retrieve relevant chunks →
  send retrieved context to Google Gemini → answer with page citations.
- **What Shruti's customisation changed (the work in this repo):**
  1. Rebuilt the notebook pipeline as a **FastAPI service** (`app/`) with a
     static HTML/JS frontend served by the same service, so it deploys as
     **one Render free web service**.
  2. Replaced the heavy retrieval stack (Sentence Transformers +
     FAISS, which need hundreds of MB and model downloads) with
     **scikit-learn TF-IDF + cosine similarity in memory** — free, instant
     to start, and fits the Render free tier (512 MB). The vector store is
     honestly an in-memory NumPy/scikit-learn matrix, not Chroma/FAISS/
     Pinecone.
  3. Added a **free default answer mode**: extractive answers that quote
     document sentences with page citations, so the app works with **no API
     key at all**. Gemini generation is an optional path, used only when
     `GOOGLE_API_KEY` is set, and it falls back to extractive on any error.
  4. Added validation and error handling the notebook had none of: PDF-only
     uploads, 10 MB / 100-page limits, empty and scanned-PDF rejection, a
     "not found in the document" refusal instead of inventing an answer.
  5. Added a **pytest suite (21 tests)**, a sample PDF, a deploy brief for
     Render, interview notes, a test report and a demo-video script.
  6. Branding/UI: new responsive frontend, mode badge, sample questions,
     loading states, citation display.

Nothing from the original repo was modified in place, and no commit, PR or
issue was made on the original repo. The original was cloned locally for
reference only (see `docs/research.md` for the full candidate comparison
that led to this choice).
