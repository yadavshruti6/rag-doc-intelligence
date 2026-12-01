"""TF-IDF retrieval over document chunks (in-memory, NumPy/scikit-learn).

How it works, in one paragraph: every chunk is turned into a TF-IDF
vector — a word is weighted high if it appears often in this chunk but
rarely in the whole document (TF = term frequency, IDF = inverse
document frequency). The question is vectorised the same way, and
chunks are ranked by cosine similarity to the question. This is lexical
retrieval: it matches words, not meanings, so "car" will not match
"automobile" — that is the honest limitation of this free tier, and the
reason the optional Gemini path exists for paraphrase-style questions.

The "vector store" here is an in-memory NumPy/scikit-learn matrix, not
Chroma, FAISS or Pinecone. That is a deliberate choice for the Render
free tier (512 MB RAM, no torch / sentence-transformers), and it is
documented as such everywhere — no fake vector-DB claims.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .chunking import Chunk


@dataclass
class RetrievedChunk:
    chunk: Chunk
    score: float


class Retriever:
    def __init__(self, chunks: list[Chunk]):
        if not chunks:
            raise ValueError("Cannot build a retriever with no chunks.")
        self.chunks = chunks
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2), stop_words="english", sublinear_tf=True)
        self.matrix = self.vectorizer.fit_transform([c.text for c in chunks])

    def search(self, question: str, top_k: int = 3) -> list[RetrievedChunk]:
        question = (question or "").strip()
        if not question:
            raise ValueError("Question must not be empty.")
        query_vec = self.vectorizer.transform([question])
        scores = cosine_similarity(query_vec, self.matrix)[0]
        ranked = np.argsort(scores)[::-1][: max(1, top_k)]
        return [RetrievedChunk(chunk=self.chunks[i], score=float(scores[i]))
                for i in ranked if scores[i] > 0]
