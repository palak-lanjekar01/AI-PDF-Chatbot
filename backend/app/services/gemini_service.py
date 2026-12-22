
from google import genai

from ..config import GEMINI_API_KEY, GEMINI_MODEL


if not GEMINI_API_KEY:
    raise RuntimeError("Gemini API key is missing from .env")


# Initialize Gemini client
client = genai.Client(api_key=GEMINI_API_KEY)


def generate_answer(prompt: str) -> str:
    """
    Generate an answer using the Gemini model.
    """

    if not prompt or not prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        answer = response.text

        if not answer:
            raise RuntimeError("Gemini returned an empty response.")

        return answer.strip()

    except Exception as error:
        raise RuntimeError(
            f"Gemini answer generation failed: {error}"
        ) from error
