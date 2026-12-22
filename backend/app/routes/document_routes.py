from fastapi.responses import FileResponse
from fastapi import HTTPException

from pathlib import Path
from fastapi import HTTPException
from ..models import ChatMessage, ChatSession
from ..services.vector_service import delete_document_vectors

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Document, ChatSession
from ..services.vector_service import collection

router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"]
)


# Get all uploaded documents
@router.get("/")
def get_documents(db: Session = Depends(get_db)):

    documents = (
        db.query(Document)
        .order_by(Document.uploaded_at.desc())
        .all()
    )

    return {
        "total": len(documents),
        "documents": [
            {
                "id": doc.id,
                "filename": doc.filename,
                "page_count": doc.page_count,
                "status": doc.status,
                "uploaded_at": (
                    doc.uploaded_at.isoformat()
                    if doc.uploaded_at else None
                )
            }
            for doc in documents
        ]
    }


# Get dashboard statistics
@router.get("/stats")
def get_document_stats(db: Session = Depends(get_db)):

    document_count = db.query(Document).count()
    session_count = db.query(ChatSession).count()
    vector_count = collection.count()

    return {
        "document_count": document_count,
        "session_count": session_count,
        "vector_count": vector_count
    }

# Delete a document and its related data

@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    db: Session = Depends(get_db)
):

    document = db.query(Document).filter(
        Document.id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    file_path = Path(document.file_path)

    try:
        # Find all chat sessions for this document
        sessions = db.query(ChatSession).filter(
            ChatSession.document_id == document_id
        ).all()

        session_ids = [session.id for session in sessions]

        # Delete messages belonging to those sessions
        if session_ids:
            db.query(ChatMessage).filter(
                ChatMessage.session_id.in_(session_ids)
            ).delete(synchronize_session=False)

        # Delete chat sessions
        db.query(ChatSession).filter(
            ChatSession.document_id == document_id
        ).delete(synchronize_session=False)

        # Delete document record
        db.delete(document)
        db.commit()

    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Database deletion failed: {str(error)}"
        )

    # Delete associated vectors
    try:
        delete_document_vectors(document_id)
    except Exception as error:
        print(f"Vector deletion warning: {error}")

    # Delete uploaded PDF file
    try:
        if file_path.exists():
            file_path.unlink()
    except OSError as error:
        print(f"File deletion warning: {error}")

    return {
        "message": "Document and related chat history deleted successfully.",
        "document_id": document_id
    }

# Preview an uploaded PDF in the browser

@router.get("/{document_id}/preview")
def preview_document(
    document_id: int,
    db: Session = Depends(get_db)
):

    document = db.query(Document).filter(
        Document.id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    file_path = Path(document.file_path)

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="PDF file not found on server."
        )

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        headers={
            "Content-Disposition": "inline"
        }
    )


# Download an uploaded PDF

@router.get("/{document_id}/download")
def download_document(
    document_id: int,
    db: Session = Depends(get_db)
):

    document = db.query(Document).filter(
        Document.id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    file_path = Path(document.file_path)

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="PDF file not found on server."
        )

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=Path(document.filename).name
    )
