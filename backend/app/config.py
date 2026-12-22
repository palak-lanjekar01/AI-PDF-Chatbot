
import os
from pathlib import Path
from dotenv import load_dotenv

# Find project root
BASE_DIR = Path(__file__).resolve().parents[2]

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# Application settings
APP_NAME = os.getenv("APP_NAME", "AI PDF Chatbot")
APP_ENV = os.getenv("APP_ENV", "development")
DEBUG = os.getenv("DEBUG", "True").lower() == "true"

# Gemini settings
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
)

# Database settings
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./ai_pdf_chatbot.db"
)

# Vector database settings
CHROMA_DB_PATH = BASE_DIR / os.getenv(
    "CHROMA_DB_PATH",
    "chroma_db"
)

# PDF upload settings
UPLOAD_DIR = BASE_DIR / os.getenv(
    "UPLOAD_DIR",
    "uploads"
)

MAX_FILE_SIZE_MB = int(
    os.getenv("MAX_FILE_SIZE_MB", "20")
)

# Create required directories
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
CHROMA_DB_PATH.mkdir(parents=True, exist_ok=True)

print(f"{APP_NAME} configuration loaded successfully!")
