"""Shared isolated Flask test fixtures for ImpactScope."""

from pathlib import Path
import sys
import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app import create_app
from config import TestConfig
from services.analysis_service import AnalysisService
from services.project_service import ProjectService


@pytest.fixture()
def app_factory(tmp_path):
    """Create isolated Flask apps backed by per-test temp directories."""

    def _factory(name: str = "app", csrf_enabled: bool = False, seed_sample: str | None = None):
        base = tmp_path / name

        class LocalCfg(TestConfig):
            TESTING = True
            WTF_CSRF_ENABLED = csrf_enabled
            INSTANCE_DIR = base / "instance"
            DATABASE_PATH = INSTANCE_DIR / f"{name}.db"
            UPLOAD_FOLDER = base / "uploads"
            EXTRACTED_FOLDER = base / "extracted"
            REPORTS_FOLDER = base / "reports"

        app = create_app(LocalCfg)
        if seed_sample:
            with app.app_context():
                pid, _ = ProjectService.create_from_sample(seed_sample, version_label="v1.0")
                AnalysisService.run_project_analysis(pid)
        return app

    return _factory
