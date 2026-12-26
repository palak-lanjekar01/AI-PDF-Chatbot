from backend.app.services.chunking_service import chunk_text


def test_chunk_text_returns_chunks():
    text = "This is a sample PDF document. " * 100

    chunks = chunk_text(text)

    assert len(chunks) > 0
    assert all("text" in chunk for chunk in chunks)
    assert all("page" in chunk for chunk in chunks)


def test_chunk_text_preserves_content():
    text = "Artificial Intelligence is transforming technology."

    chunks = chunk_text(text)

    combined_text = " ".join(chunk["text"] for chunk in chunks)

    assert "Artificial Intelligence" in combined_text


def test_chunk_text_empty_input():
    chunks = chunk_text("")

    assert chunks == []