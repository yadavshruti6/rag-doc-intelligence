"""In-memory document store: one uploaded document at a time.

Deliberately simple and honest: the index lives in RAM for the life of
the process. Restarting the service (including a Render free-tier
restart/sleep) clears it, and the user re-uploads. That is a documented
limitation, not a bug — a persistent store (Chroma on disk, Postgres +
pgvector) is the natural next step, listed in the README.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .chunking import Chunk
from .retrieval import Retriever


@dataclass
class DocumentStore:
    filename: str = ""
    pages: int = 0
    chunks: list[Chunk] = field(default_factory=list)
    retriever: Retriever | None = None

    def load(self, filename: str, pages: int, chunks: list[Chunk]) -> None:
        self.filename = filename
        self.pages = pages
        self.chunks = chunks
        self.retriever = Retriever(chunks)

    def clear(self) -> None:
        self.filename = ""
        self.pages = 0
        self.chunks = []
        self.retriever = None

    @property
    def loaded(self) -> bool:
        return self.retriever is not None


# Single process-wide store (Render free tier runs one worker).
store = DocumentStore()
