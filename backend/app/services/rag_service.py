
from .embedding_service import generate_embeddings
from .vector_service import search_document_chunks
from .gemini_service import generate_answer


def answer_document_question(
    document_id: int,
    question: str,
    top_k: int = 5
):
    """
    Answer a question using information retrieved
    from a specific uploaded PDF.
    """

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    if document_id <= 0:
        raise ValueError("Invalid document ID.")

    # STEP 1: Convert the user's question into an embedding
    question_embedding = generate_embeddings(
        [question.strip()]
    )[0]

    # STEP 2: Search for relevant PDF chunks
    matches = search_document_chunks(
        query_embedding=question_embedding,
        document_id=document_id,
        top_k=top_k
    )

    # STEP 3: Handle cases where no relevant content exists
    if not matches:
        return {
            "answer": (
                "I couldn't find relevant information in this "
                "document to answer your question."
            ),
            "sources": []
        }

    # STEP 4: Prepare context from retrieved PDF chunks
    context_parts = []
    sources = []

    for match in matches:
        page_number = match["page"]

        context_parts.append(
            f"[Page {page_number}]\n{match['text']}"
        )

        sources.append({
            "page": page_number,
            "relevance_distance": match["distance"]
        })

    context = "\n\n".join(context_parts)

    # STEP 5: Create the prompt for Gemini
    prompt = f"""
You are an AI assistant that answers questions about PDF documents.

Follow these rules carefully:

1. Answer using ONLY the information in the provided PDF context.
2. Do not invent facts or use outside knowledge.
3. If the answer is not available in the context, clearly say:
   "The answer is not available in the uploaded document."
4. Keep the answer clear, accurate and easy to understand.
5. Include page citations in your answer using this format:
   [Page 1], [Page 2], etc.
6. Do not claim that information comes from a page unless
   that page number is shown in the context.

PDF CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

    # STEP 6: Generate the final answer
    answer = generate_answer(prompt)

    return {
        "answer": answer,
        "sources": sources
    }
