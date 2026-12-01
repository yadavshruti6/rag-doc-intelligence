from app.chunking import chunk_page_text, chunk_pages


def test_short_text_is_one_chunk():
    chunks = chunk_page_text("Hello world. This is a short page.", page=1,
                             source="a.pdf", start_id=0)
    assert len(chunks) == 1
    assert chunks[0].page == 1
    assert "Hello world" in chunks[0].text


def test_empty_text_gives_no_chunks():
    assert chunk_page_text("   ", page=1, source="a.pdf", start_id=0) == []
    assert chunk_page_text("", page=2, source="a.pdf", start_id=0) == []


def test_long_text_splits_into_multiple_chunks_with_overlap():
    text = " ".join(f"Sentence number {i} about retrieval and documents."
                    for i in range(40))
    chunks = chunk_page_text(text, page=3, source="a.pdf", start_id=0,
                             chunk_size=200, chunk_overlap=50)
    assert len(chunks) >= 3
    assert all(c.page == 3 for c in chunks)
    assert all(len(c.text) <= 260 for c in chunks)  # size + overlap tail
    assert chunks[0].id == 0 and chunks[1].id == 1


def test_chunk_pages_preserves_page_numbers():
    pages = [(1, "First page about cats."), (2, "Second page about dogs.")]
    chunks = chunk_pages(pages, source="a.pdf")
    assert [c.page for c in chunks] == [1, 2]
    assert chunks[0].source == "a.pdf"


def test_very_long_sentence_is_hard_split():
    text = "x" * 1000
    chunks = chunk_page_text(text, page=1, source="a.pdf", start_id=0,
                             chunk_size=800, chunk_overlap=150)
    assert len(chunks) == 2
    assert "".join(c.text for c in chunks) == text
