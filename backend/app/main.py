
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from .database import create_tables, get_db
from .models import Document
from .config import APP_NAME, BASE_DIR

from .routes.upload_routes import router as upload_router
from .routes.chat_routes import router as chat_router
from .routes.document_routes import router as document_router


# Modern FastAPI lifespan configuration
@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    print("AI PDF CHATBOT BACKEND STARTED SUCCESSFULLY!")

    yield

    print("AI PDF CHATBOT BACKEND SHUTDOWN COMPLETE!")


# Initialize FastAPI
app = FastAPI(
    title=APP_NAME,
    description="AI-powered PDF Question Answering Application",
    version="1.0.0",
    lifespan=lifespan
)


# Frontend directories
TEMPLATE_DIR = BASE_DIR / "frontend" / "templates"
STATIC_DIR = BASE_DIR / "frontend" / "static"

templates = Jinja2Templates(
    directory=str(TEMPLATE_DIR)
)


# Serve CSS and JavaScript files
app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static"
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:8000",
        "http://localhost:8000"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type", "Authorization"]
)


# Register API routes
app.include_router(upload_router)
app.include_router(chat_router)
app.include_router(document_router)


# Frontend dashboard
@app.get("/")
def dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


# Health check
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": APP_NAME
    }


# Chat page
@app.get("/chat/{document_id}")
def chat_page(
    document_id: int,
    request: Request,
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

    return templates.TemplateResponse(
        request=request,
        name="chat.html",
        context={
            "document": document
        }
    )
