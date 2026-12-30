"""Application configuration for ImpactScope."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Config:
    """Base configuration used by Flask and background analysis services."""

    APP_NAME = "ImpactScope"
    APP_TAGLINE = "Python Software Change Impact & Dependency Intelligence"
    SECRET_KEY = os.environ.get("IMPACTSCOPE_SECRET_KEY", "impactscope-local-dev-key-change-in-prod")

    BASE_DIR = BASE_DIR
    INSTANCE_DIR = BASE_DIR / "instance"
    DATABASE_PATH = Path(
        os.environ.get("IMPACTSCOPE_DATABASE_PATH", str(INSTANCE_DIR / "impactscope.db"))
    )

    UPLOAD_FOLDER = BASE_DIR / "uploads"
    EXTRACTED_FOLDER = BASE_DIR / "extracted_projects"
    REPORTS_FOLDER = BASE_DIR / "generated_reports"
    SAMPLE_PROJECTS_DIR = BASE_DIR / "sample_projects"

    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50 MB ZIP upload ceiling
    MAX_EXTRACTED_SIZE = 120 * 1024 * 1024  # 120 MB uncompressed Zip-Slip / Zip-Bomb protection
    MAX_EXTRACTED_FILES = 5000
    ALLOWED_EXTENSIONS = {"zip"}

    JSON_SORT_KEYS = False
    WTF_CSRF_ENABLED = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"


class TestConfig(Config):
    """Isolated configuration for automated pytest runs."""

    TESTING = True
    WTF_CSRF_ENABLED = False
