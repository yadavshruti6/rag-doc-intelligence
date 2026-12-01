"""Configuration for RAG Document Intelligence.

All settings come from the environment with safe defaults, so the app
runs with no key at all. Nothing secret is ever hard-coded here.
"""
import os

MAX_FILE_SIZE_MB = int(os.environ.get("MAX_FILE_SIZE_MB", "10"))
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
MAX_PAGES = int(os.environ.get("MAX_PAGES", "100"))

# Chunking: ~800 characters with 150 characters of overlap keeps a chunk
# small enough to quote as evidence and large enough to keep context.
CHUNK_SIZE = int(os.environ.get("CHUNK_SIZE", "800"))
CHUNK_OVERLAP = int(os.environ.get("CHUNK_OVERLAP", "150"))

TOP_K = int(os.environ.get("TOP_K", "3"))
# TF-IDF cosine similarity below this is treated as "not found in the
# document". Tuned on the sample document in sample_docs/ (see TEST-REPORT).
MIN_SCORE = float(os.environ.get("MIN_SCORE", "0.08"))

GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY", "").strip()
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")
GEMINI_TIMEOUT_SECONDS = int(os.environ.get("GEMINI_TIMEOUT_SECONDS", "20"))

PORT = int(os.environ.get("PORT", "8000"))
