"""RAG Document Intelligence — FastAPI backend + static frontend.

Endpoints:
  GET  /              -> the web UI (static/index.html)
  GET  /health        -> service + index status
  GET  /api/status    -> same status, under /api
  POST /api/upload    -> multipart PDF upload, builds the TF-IDF index
  POST /api/ask       -> {"question": "..."} -> answer + page citations
  POST /api/clear     -> clear the in-memory index

Run locally:  uvicorn app.main:app --reload --port 8000
Run on Render: uvicorn app.main:app --host 0.0.0.0 --port $PORT
"""
from __future__ import annotations

import os

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import config
from .answering import build_extractive_answer
from .chunking import chunk_pages
from .gemini import generate_answer
from .pdf_loader import extract_pages
from .store import store

app = FastAPI(
    title="RAG Document Intelligence",
    description=("Upload a PDF and ask questions about it. Answers quote "
                 "the document with page citations. Free tier: TF-IDF "
                 "retrieval + extractive answers; optional Gemini "
                 "generation when GOOGLE_API_KEY is set."),
    version="1.0.0",
)

STATIC_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)
    top_k: int = Field(default=config.TOP_K, ge=1, le=5)


class AskResponse(BaseModel):
    found: bool
    answer: str
    mode: str
    citations: list[dict]


def _status() -> dict:
    return {
        "status": "ok",
        "service": "rag-doc-intelligence",
        "mode": "generative (Gemini)" if config.GOOGLE_API_KEY else "extractive",
        "gemini_configured": bool(config.GOOGLE_API_KEY),
        "document_loaded": store.loaded,
        "document": store.filename or None,
        "pages": store.pages,
        "chunks": len(store.chunks),
    }


@app.get("/health")
def health() -> dict:
    return _status()


@app.get("/api/status")
def api_status() -> dict:
    return _status()


@app.post("/api/upload")
async def upload(file: UploadFile = File(...)) -> dict:
    filename = file.filename or ""
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")
    pdf_bytes = await file.read()
    if len(pdf_bytes) == 0:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    if len(pdf_bytes) > config.MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=400,
            detail=f"File is larger than the {config.MAX_FILE_SIZE_MB} MB limit.")
    try:
        pages = extract_pages(pdf_bytes, max_pages=config.MAX_PAGES)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    chunks = chunk_pages(pages, source=filename,
                         chunk_size=config.CHUNK_SIZE,
                         chunk_overlap=config.CHUNK_OVERLAP)
    if not chunks:
        raise HTTPException(status_code=400,
                            detail="No usable text chunks could be made from this PDF.")
    store.load(filename, len(pages), chunks)
    return {
        "filename": filename,
        "pages": len(pages),
        "chunks": len(chunks),
        "characters": sum(len(t) for _, t in pages),
        "message": f"Indexed {len(chunks)} chunks from {len(pages)} pages.",
    }


@app.post("/api/ask", response_model=AskResponse)
async def ask(req: AskRequest) -> AskResponse:
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question must not be empty.")
    if not store.loaded or store.retriever is None:
        raise HTTPException(
            status_code=400,
            detail="No document is loaded yet. Upload a PDF first.")
    retrieved = store.retriever.search(question, top_k=req.top_k)
    result = build_extractive_answer(question, retrieved, min_score=config.MIN_SCORE)
    if result["found"] and config.GOOGLE_API_KEY:
        context = "\n\n".join(
            f"[p. {c['page']}] {c['excerpt']}" for c in result["citations"])
        generated = generate_answer(question, context)
        if generated:
            result["answer"] = generated
            result["mode"] = "generative (Gemini)"
    return AskResponse(**result)


@app.post("/api/clear")
def clear() -> dict:
    store.clear()
    return {"cleared": True, "message": "Document index cleared."}


@app.get("/")
def index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
