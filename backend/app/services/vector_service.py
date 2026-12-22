
import uuid
import chromadb

from ..config import CHROMA_DB_PATH

# Initialize persistent ChromaDB
client = chromadb.PersistentClient(path=str(CHROMA_DB_PATH))

collection = client.get_or_create_collection(
    name="pdf_documents",
    metadata={"hnsw:space": "cosine"}
)


def store_document_chunks(
    document_id: int,
    chunks: list[dict],
    embeddings: list[list[float]]
):
    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings count mismatch.")

    if not chunks:
        return 0

    ids = [
        f"doc_{document_id}_{uuid.uuid4().hex}"
        for _ in chunks
    ]

    collection.add(
        ids=ids,
        documents=[chunk["text"] for chunk in chunks],
        embeddings=embeddings,
        metadatas=[
            {
                "document_id": document_id,
                "page": chunk["page"]
            }
            for chunk in chunks
        ]
    )

    return len(chunks)


def search_document_chunks(
    query_embedding: list[float],
    document_id: int,
    top_k: int = 5
):
    if top_k <= 0:
        return []

    # Count chunks belonging to this particular document
    existing = collection.get(
        where={"document_id": document_id},
        limit=top_k
    )

    available = len(existing["ids"])

    if available == 0:
        return []

    result = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, available),
        where={"document_id": document_id},
        include=["documents", "metadatas", "distances"]
    )

    matches = []

    if result["documents"] and result["documents"][0]:
        for text, metadata, distance in zip(
            result["documents"][0],
            result["metadatas"][0],
            result["distances"][0]
        ):
            matches.append({
                "text": text,
                "page": metadata["page"],
                "document_id": metadata["document_id"],
                "distance": distance
            })

    return matches


def delete_document_vectors(document_id: int):
    collection.delete(
        where={"document_id": document_id}
    )
