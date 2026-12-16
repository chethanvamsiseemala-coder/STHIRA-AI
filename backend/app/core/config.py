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

    FRONTEND_ORIGINS = [
        origin.strip().rstrip("/")
        for origin in os.getenv(
            "FRONTEND_ORIGINS",
            "http://localhost:5173"
        ).split(",")
        if origin.strip()
    ]


settings = Settings()