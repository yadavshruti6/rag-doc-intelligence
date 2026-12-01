"""Generate sample_docs/sample-rag-guide.pdf (3 pages, plain text).

Uses only the Python standard library — no reportlab needed — by
writing a minimal valid PDF. Run:  python scripts/make_sample_pdf.py
The sample text is original, written for this project, and is what the
demo video and the manual curl test ask questions about.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pdf_writer import make_pdf  # noqa: E402

PAGES = [
    ["What is Retrieval-Augmented Generation?",
     "Retrieval-Augmented Generation, known as RAG, combines a retriever with a language model.",
     "The retriever finds relevant passages from a document collection, and the language model uses those passages as context to answer questions.",
     "This grounding reduces hallucinations, because the answer must come from the retrieved text rather than only from the model's memory."],
    ["How does chunking work in this system?",
     "Chunking splits a long document into smaller overlapping pieces of about 800 characters.",
     "Each chunk keeps the page number it came from, so every answer can cite its source page.",
     "A 150-character overlap is carried across chunk boundaries so that a sentence split across two chunks is not lost."],
    ["What are the limitations of TF-IDF retrieval?",
     "TF-IDF retrieval ranks chunks by word overlap with the question, using term frequency and inverse document frequency.",
     "Its main limitation is that it matches words, not meanings: a question about cars will not match a passage about automobiles.",
     "It also ignores word order beyond two-word phrases, and it cannot answer questions whose answer is not written in the document."],
]

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "sample_docs",
                       "sample-rag-guide.pdf")
    with open(out, "wb") as f:
        f.write(make_pdf(PAGES))
    print(f"Wrote {out} ({os.path.getsize(out)} bytes, 3 pages)")
