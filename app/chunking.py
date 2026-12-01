"""Split extracted PDF text into overlapping chunks, keeping page numbers.

Why chunk at all? An LLM (or a reader) cannot usefully swallow a whole
50-page PDF at once, and retrieval works best on short passages. Each
chunk remembers the page it came from, so every answer can cite it.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class Chunk:
    id: int
    text: str
    page: int  # 1-based page number, as a human would cite it
    source: str


def _split_into_sentences(text: str) -> list[str]:
    """Split on sentence boundaries, keeping the punctuation."""
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def chunk_page_text(text: str, page: int, source: str, start_id: int,
                    chunk_size: int = 800, chunk_overlap: int = 150) -> list[Chunk]:
    """Chunk one page of text. Sentences are never split mid-sentence
    unless a single sentence is longer than ``chunk_size``."""
    text = " ".join(text.split())  # collapse whitespace / newlines
    if not text:
        return []
    sentences = _split_into_sentences(text)
    chunks: list[Chunk] = []
    current = ""
    chunk_id = start_id
    for sentence in sentences:
        # A very long single sentence is hard-split so no chunk explodes.
        while len(sentence) > chunk_size:
            piece, sentence = sentence[:chunk_size], sentence[chunk_size:]
            if current:
                chunks.append(Chunk(id=chunk_id, text=current.strip(),
                                    page=page, source=source))
                chunk_id += 1
                current = ""
            chunks.append(Chunk(id=chunk_id, text=piece.strip(),
                                page=page, source=source))
            chunk_id += 1
        candidate = f"{current} {sentence}".strip() if current else sentence
        if len(candidate) <= chunk_size:
            current = candidate
        else:
            if current:
                chunks.append(Chunk(id=chunk_id, text=current.strip(),
                                    page=page, source=source))
                chunk_id += 1
                # Overlap: carry the tail of the finished chunk forward so
                # context is not lost at a boundary.
                tail = current[-chunk_overlap:] if chunk_overlap else ""
                current = f"{tail} {sentence}".strip() if tail else sentence
            else:
                current = sentence
    if current:
        chunks.append(Chunk(id=chunk_id, text=current.strip(),
                            page=page, source=source))
    return chunks


def chunk_pages(pages: list[tuple[int, str]], source: str,
                chunk_size: int = 800, chunk_overlap: int = 150) -> list[Chunk]:
    """Chunk a whole document. ``pages`` is [(page_number, text), ...]."""
    chunks: list[Chunk] = []
    for page, text in pages:
        chunks.extend(chunk_page_text(text, page, source, len(chunks),
                                      chunk_size, chunk_overlap))
    return chunks
