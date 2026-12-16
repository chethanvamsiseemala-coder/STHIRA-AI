import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


class Settings:

    PROJECT_NAME = "STHIRA AI"

    API_PREFIX = "/api/v1"

    SUPABASE_URL = os.getenv(
        "SUPABASE_URL", ""
    ).strip().rstrip("/")

    SUPABASE_PUBLISHABLE_KEY = os.getenv(
        "SUPABASE_PUBLISHABLE_KEY", ""
    ).strip()

    SUPABASE_SECRET_KEY = os.getenv(
        "SUPABASE_SECRET_KEY", ""
    ).strip()

    GEMINI_API_KEY = os.getenv(
        "GEMINI_API_KEY", ""
    ).strip()

    FRONTEND_ORIGINS = [
        origin.strip().rstrip("/")
        for origin in os.getenv(
            "FRONTEND_ORIGINS",
            "http://localhost:5173"
        ).split(",")
        if origin.strip()
    ]

    DOCUMENTS_BUCKET = os.getenv(
        "DOCUMENTS_BUCKET",
        "property-documents",
    )

    REPORTS_BUCKET = os.getenv(
        "REPORTS_BUCKET",
        "investigation-reports",
    )

    KNOWLEDGE_BUCKET = os.getenv(
        "KNOWLEDGE_BUCKET",
        "legal-knowledge",
    )

    MAX_UPLOAD_SIZE_MB = int(
        os.getenv("MAX_UPLOAD_SIZE_MB", "20")
    )

    MAX_UPLOAD_SIZE = (
        MAX_UPLOAD_SIZE_MB * 1024 * 1024
    )

    ALLOWED_FILE_TYPES = {
        "application/pdf": "pdf",
        "image/jpeg": "jpg",
        "image/png": "png",
        "image/webp": "webp",
    }


settings = Settings()