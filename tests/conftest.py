"""Shared test fixtures: a minimal, hand-built PDF (no external files).

The PDF below is written by hand in valid PDF syntax — two pages of
plain Helvetica text — so tests never depend on a binary fixture or on
reportlab. pypdf can extract its text.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import pytest
from fastapi.testclient import TestClient

from pdf_writer import make_pdf

from app.main import app


SAMPLE_PAGES = [
    ["Retrieval-Augmented Generation, known as RAG, combines a retriever with a language model.",
     "The retriever finds relevant passages from a document collection.",
     "The language model then uses those passages as context to answer questions."],
    ["Chunking splits a long document into smaller overlapping pieces.",
     "Each chunk keeps its page number so answers can cite their source.",
     "TF-IDF retrieval ranks chunks by word overlap with the question."],
]


@pytest.fixture()
def sample_pdf_bytes():
    return make_pdf(SAMPLE_PAGES)


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c
    # Reset the shared in-memory store between tests.
    from app.store import store
    store.clear()
