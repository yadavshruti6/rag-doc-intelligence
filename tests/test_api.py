"""API tests via FastAPI TestClient — no server, no network, no key."""


def _upload(client, pdf_bytes, filename="sample.pdf"):
    return client.post("/api/upload",
                       files={"file": (filename, pdf_bytes, "application/pdf")})


def test_health_reports_no_document_initially(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"
    assert res.json()["document_loaded"] is False
    assert res.json()["gemini_configured"] is False  # no key in test env


def test_homepage_serves_the_ui(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "RAG Document Intelligence" in res.text


def test_ask_before_upload_is_a_clear_400(client):
    res = client.post("/api/ask", json={"question": "What is RAG?"})
    assert res.status_code == 400
    assert "Upload a PDF first" in res.json()["detail"]


def test_upload_rejects_non_pdf(client):
    res = client.post("/api/upload",
                      files={"file": ("notes.txt", b"hello", "text/plain")})
    assert res.status_code == 400
    assert "Only PDF" in res.json()["detail"]


def test_upload_rejects_empty_file(client):
    res = client.post("/api/upload",
                      files={"file": ("empty.pdf", b"", "application/pdf")})
    assert res.status_code == 400


def test_upload_then_ask_returns_quoted_answer_with_page_citation(client, sample_pdf_bytes):
    up = _upload(client, sample_pdf_bytes)
    assert up.status_code == 200, up.text
    assert up.json()["pages"] == 2
    assert up.json()["chunks"] >= 2

    res = client.post("/api/ask", json={"question": "What is Retrieval-Augmented Generation?"})
    assert res.status_code == 200
    body = res.json()
    assert body["found"] is True
    assert body["mode"] == "extractive"
    assert "Retrieval-Augmented Generation" in body["answer"]
    assert body["citations"], "answer must carry citations"
    assert body["citations"][0]["page"] == 1
    assert all("page" in c and "excerpt" in c for c in body["citations"])


def test_ask_about_chunking_cites_page_2(client, sample_pdf_bytes):
    _upload(client, sample_pdf_bytes)
    res = client.post("/api/ask", json={"question": "How does chunking work?"})
    body = res.json()
    assert body["found"] is True
    assert any(c["page"] == 2 for c in body["citations"])


def test_unrelated_question_is_refused_not_invented(client, sample_pdf_bytes):
    _upload(client, sample_pdf_bytes)
    res = client.post("/api/ask", json={"question": "What is the capital of Mars?"})
    body = res.json()
    assert body["found"] is False
    assert "couldn't find" in body["answer"]
    assert body["citations"] == []


def test_empty_question_is_rejected(client, sample_pdf_bytes):
    _upload(client, sample_pdf_bytes)
    res = client.post("/api/ask", json={"question": "   "})
    assert res.status_code in (400, 422)


def test_clear_empties_the_index(client, sample_pdf_bytes):
    _upload(client, sample_pdf_bytes)
    assert client.post("/api/clear").status_code == 200
    assert client.get("/health").json()["document_loaded"] is False
    res = client.post("/api/ask", json={"question": "What is RAG?"})
    assert res.status_code == 400
