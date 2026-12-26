
import pytest
from backend.app.services import pdf_service


class FakePage:
    def __init__(self, text):
        self.text = text

    def extract_text(self):
        return self.text


class FakePDFReader:
    def __init__(self, file):
        self.is_encrypted = False
        self.pages = [
            FakePage("This is the first page."),
            FakePage("This is the second page.")
        ]


def test_extract_pdf_text_success(monkeypatch):
    monkeypatch.setattr(
        pdf_service,
        "PdfReader",
        FakePDFReader
    )

    result = pdf_service.extract_pdf_text(b"%PDF-test")

    assert "This is the first page." in result["text"]
    assert "This is the second page." in result["text"]
    assert "[Page 1]" in result["text"]
    assert "[Page 2]" in result["text"]
    assert result["page_count"] == 2


def test_extract_pdf_text_encrypted(monkeypatch):
    class EncryptedPDFReader:
        def __init__(self, file):
            self.is_encrypted = True

    monkeypatch.setattr(
        pdf_service,
        "PdfReader",
        EncryptedPDFReader
    )

    with pytest.raises(
        ValueError,
        match="Password-protected"
    ):
        pdf_service.extract_pdf_text(b"%PDF-test")


def test_extract_pdf_text_no_readable_content(monkeypatch):
    class EmptyPDFReader:
        def __init__(self, file):
            self.is_encrypted = False
            self.pages = [
                FakePage(""),
                FakePage(None)
            ]

    monkeypatch.setattr(
        pdf_service,
        "PdfReader",
        EmptyPDFReader
    )

    with pytest.raises(
        ValueError,
        match="No readable text"
    ):
        pdf_service.extract_pdf_text(b"%PDF-test")


def test_extract_pdf_text_invalid_pdf(monkeypatch):
    def raise_error(file):
        raise Exception("Invalid PDF structure")

    monkeypatch.setattr(
        pdf_service,
        "PdfReader",
        raise_error
    )

    with pytest.raises(
        ValueError,
        match="Unable to read PDF"
    ):
        pdf_service.extract_pdf_text(b"invalid")
