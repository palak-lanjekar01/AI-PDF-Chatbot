
import pytest
from backend.app.services import rag_service


def test_empty_question():
    with pytest.raises(
        ValueError,
        match="Question cannot be empty"
    ):
        rag_service.answer_document_question(1, "   ")


def test_invalid_document_id():
    with pytest.raises(
        ValueError,
        match="Invalid document ID"
    ):
        rag_service.answer_document_question(0, "What is this PDF about?")


def test_no_relevant_chunks(monkeypatch):
    monkeypatch.setattr(
        rag_service,
        "generate_embeddings",
        lambda questions: [[0.1, 0.2, 0.3]]
    )

    monkeypatch.setattr(
        rag_service,
        "search_document_chunks",
        lambda **kwargs: []
    )

    result = rag_service.answer_document_question(
        1,
        "What is this PDF about?"
    )

    assert "couldn't find relevant information" in result["answer"]
    assert result["sources"] == []


def test_successful_rag_answer(monkeypatch):
    monkeypatch.setattr(
        rag_service,
        "generate_embeddings",
        lambda questions: [[0.1, 0.2, 0.3]]
    )

    monkeypatch.setattr(
        rag_service,
        "search_document_chunks",
        lambda **kwargs: [
            {
                "page": 1,
                "text": "Artificial intelligence enables machines to perform tasks.",
                "distance": 0.15
            }
        ]
    )

    def fake_generate_answer(prompt):
        assert "Artificial intelligence" in prompt
        assert "What is artificial intelligence?" in prompt
        assert "[Page 1]" in prompt

        return "Artificial intelligence enables machines to perform tasks. [Page 1]"

    monkeypatch.setattr(
        rag_service,
        "generate_answer",
        fake_generate_answer
    )

    result = rag_service.answer_document_question(
        1,
        "What is artificial intelligence?"
    )

    assert "Artificial intelligence" in result["answer"]
    assert len(result["sources"]) == 1
    assert result["sources"][0]["page"] == 1
    assert result["sources"][0]["relevance_distance"] == 0.15
