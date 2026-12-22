
import uuid
from pathlib import Path

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    HTTPException
)
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Document
from ..config import UPLOAD_DIR, MAX_FILE_SIZE_MB

from ..services.pdf_service import extract_pdf_text
from ..services.chunking_service import chunk_text
from ..services.embedding_service import generate_embeddings
from ..services.vector_service import (
    store_document_chunks,
    delete_document_vectors
)

router = APIRouter(
    prefix="/api/documents",
    tags=["PDF Upload"]
)



@router.post("/upload")
async def upload_pdf(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    file_path = None
    document_id = None

    try:
        # 1. Validate filename
        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="Please select a PDF file."
            )

        original_filename = Path(
            file.filename.replace("\\", "/")
        ).name

        if not original_filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are allowed."
            )

        # 2. Read file with a size limit
        max_size = MAX_FILE_SIZE_MB * 1024 * 1024
        file_content = bytearray()

        while True:
            chunk = await file.read(1024 * 1024)

            if not chunk:
                break

            file_content.extend(chunk)

            if len(file_content) > max_size:
                raise HTTPException(
                    status_code=413,
                    detail=f"Maximum file size is {MAX_FILE_SIZE_MB} MB."
                )

        content = bytes(file_content)

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        # 3. Validate PDF signature
        if not content.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file."
            )

        # 4. Extract and validate PDF content
        result = extract_pdf_text(content)

        if not result.get("text") or not result.get("text").strip():
            raise HTTPException(
                status_code=422,
                detail="No readable text found in this PDF."
            )

        chunks = chunk_text(result["text"])

        if not chunks:
            raise HTTPException(
                status_code=422,
                detail="No readable text chunks found."
            )

        # 5. Save PDF with a secure random filename
        stored_filename = f"{uuid.uuid4().hex}.pdf"
        file_path = UPLOAD_DIR / stored_filename

        file_path.write_bytes(content)

        # 6. Save document in MySQL
        document = Document(
            filename=original_filename,
            file_path=str(file_path),
            status="processing",
            extracted_text=result["text"],
            page_count=result["page_count"]
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        document_id = document.id

        # 7. Generate Gemini embeddings in batches
        all_embeddings = []

        for start in range(0, len(chunks), 50):

            batch = chunks[start:start + 50]

            batch_embeddings = generate_embeddings(
                [chunk["text"] for chunk in batch]
            )

            if len(batch_embeddings) != len(batch):
                raise RuntimeError(
                    "Embedding generation returned an unexpected result."
                )

            all_embeddings.extend(batch_embeddings)

        # 8. Store vectors in ChromaDB
        stored_count = store_document_chunks(
            document_id,
            chunks,
            all_embeddings
        )

        if stored_count != len(chunks):
            raise RuntimeError(
                "Not all document chunks were stored successfully."
            )

        # 9. Update document status
        document.status = "indexed"
        db.commit()

        return {
            "message": "PDF uploaded and indexed successfully!",
            "document_id": document.id,
            "filename": document.filename,
            "page_count": document.page_count,
            "total_chunks": stored_count,
            "status": document.status
        }

    except HTTPException:
        raise

    except Exception as error:

        print(f"PDF Upload Processing Error: {error}")

        db.rollback()

        # Clean up partially stored vectors
        if document_id is not None:
            try:
                delete_document_vectors(document_id)
            except Exception as cleanup_error:
                print(f"Vector cleanup failed: {cleanup_error}")

            # Remove incomplete MySQL record
            try:
                db.query(Document).filter(
                    Document.id == document_id
                ).delete(synchronize_session=False)

                db.commit()

            except Exception as cleanup_error:
                db.rollback()
                print(f"Database cleanup failed: {cleanup_error}")

        # Remove uploaded PDF
        if file_path and file_path.exists():
            try:
                file_path.unlink()
            except OSError as cleanup_error:
                print(f"File cleanup failed: {cleanup_error}")

        raise HTTPException(
            status_code=500,
            detail="PDF processing failed. Please try again."
        )

    finally:
        await file.close()
