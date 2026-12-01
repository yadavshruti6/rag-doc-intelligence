"""Optional generative answers via the Google Gemini free tier.

Only used when GOOGLE_API_KEY is set in the environment. Uses only the
Python standard library (urllib) — no extra SDK dependency. Any failure
(network, bad key, quota, unknown model) returns None and the caller
falls back to the extractive answer, so the app never breaks because
of the optional path.

Get a free key at https://aistudio.google.com/apikey — never commit it.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request

from . import config


def generate_answer(question: str, context: str) -> str | None:
    if not config.GOOGLE_API_KEY:
        return None
    prompt = (
        "Answer the question using ONLY the context below. "
        "If the answer is not in the context, say so clearly. "
        "Keep the answer short (2-4 sentences) and quote the most "
        "relevant phrase from the context.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}\nAnswer:"
    )
    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 400},
    }).encode("utf-8")
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{config.GEMINI_MODEL}:generateContent?key={config.GOOGLE_API_KEY}"
    )
    request = urllib.request.Request(
        url, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=config.GEMINI_TIMEOUT_SECONDS) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        candidates = data.get("candidates") or []
        parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
        text = "".join(p.get("text", "") for p in parts).strip()
        return text or None
    except (urllib.error.URLError, urllib.error.HTTPError, KeyError,
            IndexError, ValueError, TimeoutError, OSError):
        return None
