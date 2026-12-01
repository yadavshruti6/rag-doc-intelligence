# Test Report — RAG Document Intelligence (1 Dec 2026)

Tested locally by the build agent. **No live deployment exists yet** —
live checks are listed under "Not yet verified" and must be done by the
browser agent after Render deploy (see `DEPLOY-BRIEF.md` §4).

## Environment

- Python 3.12.3, fresh venv (`.venv/`, excluded from the deliverable)
- `pip install -r requirements.txt` — exit 0; imports verified
  (`fastapi`, `sklearn`, `pypdf`, `numpy`)
- Sample PDF generated with `python scripts/make_sample_pdf.py` →
  `sample_docs/sample-rag-guide.pdf` (2,329 bytes, 3 pages, original text)

## Automated tests — 21 passed, 0 failed

Command: `.venv/bin/python -m pytest -v` (run from the project root)

```
tests/test_api.py::test_health_reports_no_document_initially PASSED
tests/test_api.py::test_homepage_serves_the_ui PASSED
tests/test_api.py::test_ask_before_upload_is_a_clear_400 PASSED
tests/test_api.py::test_upload_rejects_non_pdf PASSED
tests/test_api.py::test_upload_rejects_empty_file PASSED
tests/test_api.py::test_upload_then_ask_returns_quoted_answer_with_page_citation PASSED
tests/test_api.py::test_ask_about_chunking_cites_page_2 PASSED
tests/test_api.py::test_unrelated_question_is_refused_not_invented PASSED
tests/test_api.py::test_empty_question_is_rejected PASSED
tests/test_api.py::test_clear_empties_the_index PASSED
tests/test_chunking.py::test_short_text_is_one_chunk PASSED
tests/test_chunking.py::test_empty_text_gives_no_chunks PASSED
tests/test_chunking.py::test_long_text_splits_into_multiple_chunks_with_overlap PASSED
tests/test_chunking.py::test_chunk_pages_preserves_page_numbers PASSED
tests/test_chunking.py::test_very_long_sentence_is_hard_split PASSED
tests/test_retrieval.py::test_top_result_matches_the_question_topic PASSED
tests/test_retrieval.py::test_different_question_ranks_a_different_chunk_first PASSED
tests/test_retrieval.py::test_scores_are_between_zero_and_one_and_descending PASSED
tests/test_retrieval.py::test_empty_question_raises PASSED
tests/test_retrieval.py::test_empty_chunks_raises PASSED
tests/test_retrieval.py::test_unrelated_words_return_low_or_no_results PASSED
21 passed, 1 warning (unrelated Starlette TestClient deprecation warning)
```

Two failures were found and fixed during testing (this is why tests
exist): an early run failed 2 API tests with `NameError: name 'page' is
not defined` in `app/answering.py` (citations used the wrong variable);
fixed to `item.chunk.page`, re-run → 21 passed. A live-server run also
showed answers pulling in an off-topic sentence from a weak second chunk
and quoting question-headings; fixed by (a) only taking evidence from
chunks scoring ≥ MIN_SCORE, (b) skipping `?`-ending sentences, and
(c) adding the sentence after a matched sentence as supporting context.
Re-tested after each fix.

## Live-server test (local uvicorn, port 8001)

Commands: `uvicorn app.main:app --host 127.0.0.1 --port 8001`, then curl.

| Check | Result |
|---|---|
| `GET /health` (no doc) | `{"status":"ok","mode":"extractive","gemini_configured":false,"document_loaded":false,"pages":0,"chunks":0}` ✓ |
| `GET /` | HTTP 200, 3,225 bytes ✓ |
| Upload `sample-rag-guide.pdf` | `{"filename":"sample-rag-guide.pdf","pages":3,"chunks":3,"characters":1152}` ✓ |
| Ask "What is retrieval-augmented generation?" | `found:true`, answer quotes p.1 definition, first citation `page:1, score:0.425` ✓ |
| Ask "How does chunking work in this system?" | `found:true`, quotes p.2, citation `page:2, score:0.325` ✓ |
| Ask "What are the limitations of TF-IDF retrieval?" | `found:true`, quotes p.3, citation `page:3, score:0.432` ✓ |
| Ask "What is the capital of Mars?" | `found:false`, "couldn't find an answer…" refusal, `citations:[]` ✓ |
| Upload a `.txt` file | HTTP 400, `{"detail":"Only PDF files are accepted."}` ✓ |
| `POST /api/clear` then `/health` | `document_loaded:false` ✓ |

## What is NOT yet verified

- **Live Render deployment** — no live URL; the browser agent must run
  the `DEPLOY-BRIEF.md` §4 checklist.
- **Generative (Gemini) path** — no API key was used or invented, so
  `app/gemini.py` has never been called successfully. Its fallback (any
  error → extractive) is by code inspection only, not by a live call.
- **Large / real-world PDFs** — only the 3-page sample (1,152 chars) and
  2-page test fixture were used. Behaviour on a 100-page PDF, tables, or
  unusual fonts is untested.
- **Concurrent users / cold start on Render free tier** — untested.
- **No performance metrics are claimed** — no latency, accuracy or
  recall numbers are stated anywhere in this repo, because none were
  measured on a benchmark.
