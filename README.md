# AI PDF Chatbot

An AI-powered PDF question-answering application that allows users to upload PDF documents and interact with their content using natural language.

## Features

- PDF document upload and validation
- Automatic PDF text extraction
- Text chunking and embedding generation
- Retrieval-Augmented Generation (RAG)
- AI-powered question answering using Google Gemini
- Semantic search using ChromaDB
- MySQL database integration
- Chat sessions and conversation history
- Source page references in AI responses
- Markdown-formatted AI answers
- Copy AI answers
- PDF preview and download
- Document search and filtering
- Document deletion

## Technology Stack

**Backend**
- Python
- FastAPI
- SQLAlchemy

**AI and RAG**
- Google Gemini API
- Gemini Embeddings
- ChromaDB

**Database**
- MySQL

**Frontend**
- HTML
- CSS
- JavaScript
- Bootstrap 5

## Project Structure

```text
AI PDF Chatbot/
├── backend/
│   └── app/
│       ├── routes/
│       ├── services/
│       ├── config.py
│       ├── database.py
│       ├── models.py
│       ├── schemas.py
│       └── main.py
├── frontend/
│   ├── static/
│   └── templates/
├── uploads/
├── chroma_db/
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd "AI PDF Chatbot"
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file using `.env.example`.

Add your own:
- Gemini API key
- MySQL database credentials
- Application configuration

Never commit your actual `.env` file.

### 6. Create the MySQL database

```sql
CREATE DATABASE ai_pdf_chatbot;
```

### 7. Start the application

```bash
python -m uvicorn backend.app.main:app --reload
```

Open:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

## How It Works

1. User uploads a PDF.
2. The backend extracts text from the document.
3. Extracted text is divided into chunks.
4. Gemini generates embeddings.
5. ChromaDB stores the document vectors.
6. User asks a question.
7. Relevant chunks are retrieved using semantic search.
8. Gemini generates an answer based on the retrieved context.
9. The application displays the answer with source page references.

## Future Improvements

- OCR support for scanned PDFs
- User authentication and authorization
- Multi-user document isolation
- Improved document management
- Production deployment
- Automated testing

## Security

- API keys are stored in environment variables.
- Uploaded files are validated.
- File size limits are enforced.
- Local uploads and vector database files are excluded from Git.

## Project Status

Active development.

## Author

Palak Lanjekar