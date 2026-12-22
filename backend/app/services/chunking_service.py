
import re

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200):
    if not text or not text.strip():
        return []

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be non-negative and smaller than chunk size.")

    # Find page markers such as [Page 1], [Page 2]
    page_pattern = r"\[Page (\d+)\]"
    parts = re.split(page_pattern, text)

    pages = []

    # If no page markers exist, treat the entire text as page 1
    if len(parts) == 1:
        pages.append((1, text.strip()))
    else:
        for index in range(1, len(parts), 2):
            page_number = int(parts[index])
            page_text = parts[index + 1].strip()
            if page_text:
                pages.append((page_number, page_text))

    chunks = []

    for page_number, page_text in pages:
        start = 0

        while start < len(page_text):
            end = start + chunk_size
            chunk = page_text[start:end].strip()

            if chunk:
                chunks.append({
                    "text": chunk,
                    "page": page_number
                })

            if end >= len(page_text):
                break

            start = end - overlap

    return chunks
