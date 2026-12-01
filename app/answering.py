"""Answer from retrieved chunks — extractive by default.

Extractive answering means: quote sentences that are actually in the
document, with the page they came from. It cannot hallucinate a fact
that is not in the text, which is exactly what you want for a document
Q&A demo. Its weakness is also clear: if the question is phrased very
differently from the document, word overlap is low and the answer is
short or refused. The optional Gemini path (app/gemini.py) paraphrases
the same retrieved context instead of quoting it.
"""
from __future__ import annotations

import re

from .retrieval import RetrievedChunk

_STOPWORDS = {
    "what", "is", "the", "a", "an", "and", "or", "of", "in", "on", "for",
    "to", "does", "do", "how", "why", "when", "where", "which", "who",
    "explain", "describe", "tell", "me", "about", "please", "can", "you",
}


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


def _query_terms(question: str) -> set[str]:
    words = re.findall(r"[a-z0-9]+", question.lower())
    return {w for w in words if w not in _STOPWORDS and len(w) > 2}


def pick_evidence_sentences(question: str, retrieved: list[RetrievedChunk],
                            max_sentences: int = 3,
                            min_score: float = 0.0) -> list[tuple[str, int]]:
    """Return [(sentence, page), ...] — the sentences in the retrieved
    chunks that share the most words with the question. Only chunks
    scoring at least ``min_score`` contribute sentences, so a weak
    second match cannot inject an off-topic sentence into the answer.
    Headings phrased as questions (ending in '?') are skipped in favour
    of declarative sentences."""
    terms = _query_terms(question)
    # (overlap, sentence, page, chunk sentences, sentence index)
    scored: list[tuple[int, str, int, list[str], int]] = []
    for item in retrieved:
        if item.score < min_score:
            continue
        sentences = _sentences(item.chunk.text)
        for idx, sentence in enumerate(sentences):
            if sentence.endswith("?"):
                continue
            words = set(re.findall(r"[a-z0-9]+", sentence.lower()))
            overlap = len(terms & words)
            if overlap:
                scored.append((overlap, sentence, item.chunk.page, sentences, idx))
    scored.sort(key=lambda x: -x[0])
    seen: set[str] = set()
    out: list[tuple[str, int]] = []

    def _add(sentence: str, page: int) -> bool:
        if sentence in seen or sentence.endswith("?"):
            return False
        seen.add(sentence)
        out.append((sentence, page))
        return len(out) >= max_sentences

    for _, sentence, page, sentences, idx in scored:
        if _add(sentence, page):
            break
        # Supporting context: the sentence right after a matched one in
        # the same chunk (it usually explains it). Still a verbatim quote.
        if idx + 1 < len(sentences) and _add(sentences[idx + 1], page):
            break
    return out


def build_extractive_answer(question: str, retrieved: list[RetrievedChunk],
                            min_score: float) -> dict:
    """Return the API answer dict. ``found=False`` when nothing retrieved
    scores above ``min_score`` — the app refuses rather than inventing."""
    if not retrieved or retrieved[0].score < min_score:
        return {
            "found": False,
            "answer": ("I couldn't find an answer to that in the uploaded "
                       "document. Try rephrasing the question using words "
                       "from the document, or upload a document that covers "
                       "this topic."),
            "mode": "extractive",
            "citations": [],
        }
    evidence = pick_evidence_sentences(question, retrieved, min_score=min_score)
    if not evidence:
        # Retrieval matched, but no single sentence shares a content word
        # with the question (e.g. a very short question). Quote the best
        # chunk's first sentence instead of refusing.
        top = retrieved[0].chunk
        declarative = [s for s in _sentences(top.text) if not s.endswith("?")]
        first = declarative or _sentences(top.text)
        evidence = [(first[0], top.page)] if first else []
    answer_lines = [s for s, _ in evidence]
    citations = [
        {"page": item.chunk.page, "chunk_id": item.chunk.id,
         "score": round(item.score, 3),
         "excerpt": item.chunk.text[:300]}
        for item in retrieved
    ]
    return {
        "found": True,
        "answer": " ".join(answer_lines),
        "mode": "extractive",
        "citations": citations,
    }
