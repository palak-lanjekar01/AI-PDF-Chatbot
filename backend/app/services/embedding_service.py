
from google import genai

from ..config import GEMINI_API_KEY


if not GEMINI_API_KEY:
    raise RuntimeError("Gemini API key is missing from .env")


client = genai.Client(api_key=GEMINI_API_KEY)

EMBEDDING_MODEL = "gemini-embedding-001"


def generate_embeddings(texts: list[str]):
    """
    Convert text into numerical embeddings using Gemini.
    """

    if not texts:
        return []

    try:
        response = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=texts
        )

        if not response.embeddings:
            raise RuntimeError("Gemini returned no embeddings.")

        if len(response.embeddings) != len(texts):
            raise RuntimeError("Embedding count does not match input count.")

        return [
            embedding.values
            for embedding in response.embeddings
        ]

    except Exception as error:
        raise RuntimeError(
            f"Gemini embedding generation failed: {error}"
        ) from error
