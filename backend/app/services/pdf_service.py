
from pypdf import PdfReader
from io import BytesIO


def extract_pdf_text(file_content: bytes):
    """
    Extract text from an uploaded PDF.
    Returns extracted text and page count.
    """

    try:
        pdf_file = BytesIO(file_content)
        reader = PdfReader(pdf_file)

        if reader.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")

        extracted_pages = []

        for page_number, page in enumerate(reader.pages, start=1):
            page_text = page.extract_text() or ""

            if page_text.strip():
                extracted_pages.append(
                    f"[Page {page_number}]\n{page_text}"
                )

        if not extracted_pages:
            raise ValueError(
                "No readable text found. The PDF may contain scanned images."
            )

        return {
            "text": "\n\n".join(extracted_pages),
            "page_count": len(reader.pages)
        }

    except ValueError:
        raise

    except Exception as error:
        raise ValueError(
            f"Unable to read PDF: {str(error)}"
        )
