
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Document, ChatSession, ChatMessage
from ..services.rag_service import answer_document_question

router = APIRouter(
    prefix="/api/chat",
    tags=["AI Chat"]
)


# Request format for asking questions
class ChatRequest(BaseModel):
    document_id: int
    question: str = Field(min_length=1, max_length=5000)
    session_id: int | None = None


@router.post("/ask")
def ask_question(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    try:
        # STEP 1: Check whether the document exists
        document = db.query(Document).filter(
            Document.id == request.document_id
        ).first()

        if not document:
            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        if document.status != "indexed":
            raise HTTPException(
                status_code=400,
                detail="Document is not ready for chatting."
            )

        # STEP 2: Find an existing chat session or create one
        if request.session_id:
            chat_session = db.query(ChatSession).filter(
                ChatSession.id == request.session_id,
                ChatSession.document_id == request.document_id
            ).first()

            if not chat_session:
                raise HTTPException(
                    status_code=404,
                    detail="Chat session not found for this document."
                )

        else:
            chat_session = ChatSession(
                document_id=document.id,
                title=request.question[:100]
            )

            db.add(chat_session)
            db.commit()
            db.refresh(chat_session)

        # STEP 3: Save the user's question
        user_message = ChatMessage(
            session_id=chat_session.id,
            role="user",
            content=request.question.strip()
        )

        db.add(user_message)
        db.commit()

        # STEP 4: Generate an answer using the RAG pipeline
        result = answer_document_question(
            document_id=document.id,
            question=request.question.strip()
        )

        # STEP 5: Save the AI response
        assistant_message = ChatMessage(
            session_id=chat_session.id,
            role="assistant",
            content=result["answer"]
        )

        db.add(assistant_message)
        db.commit()

        # STEP 6: Return the response
        return {
            "message": "Answer generated successfully!",
            "document_id": document.id,
            "session_id": chat_session.id,
            "question": request.question,
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except HTTPException:
        raise

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Unable to process question: {str(error)}"
        )

# Get chat history for a document

@router.get("/documents/{document_id}/sessions")
def get_document_chat_history(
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

    sessions = (
        db.query(ChatSession)
        .filter(ChatSession.document_id == document_id)
        .order_by(ChatSession.created_at.desc())
        .all()
    )

    return {
        "document_id": document_id,
        "total_sessions": len(sessions),
        "sessions": [
            {
                "session_id": session.id,
                "title": session.title,
                "created_at": (
                    session.created_at.isoformat()
                    if session.created_at else None
                ),
                "messages": [
                    {
                        "role": message.role,
                        "content": message.content,
                        "created_at": (
                            message.created_at.isoformat()
                            if message.created_at else None
                        )
                    }
                    for message in sorted(
                        session.messages,
                        key=lambda message: (
                            message.created_at,
                            message.id
                        )
                    )
                ]
            }
            for session in sessions
        ]
    }
