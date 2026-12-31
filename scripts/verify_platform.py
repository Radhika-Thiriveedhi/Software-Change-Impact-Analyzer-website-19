"""Isolated Flask end-to-end smoke runner for ImpactScope."""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app
from config import TestConfig


def run_smoke_verification() -> dict:
    """Boot isolated app, import sample repo, and verify HTML/JSON endpoints."""
    with tempfile.TemporaryDirectory(prefix="is_smoke_", ignore_cleanup_errors=True) as tmp_dir:
        tmp = Path(tmp_dir)

        class SmokeCfg(TestConfig):
            TESTING = True
            WTF_CSRF_ENABLED = False
            INSTANCE_DIR = tmp / "instance"
            DATABASE_PATH = INSTANCE_DIR / "smoke.db"
            UPLOAD_FOLDER = tmp / "uploads"
            EXTRACTED_FOLDER = tmp / "extracted"
            REPORTS_FOLDER = tmp / "reports"

        client = create_app(SmokeCfg).test_client()
        if client.post("/compare/sample-demo", follow_redirects=True).status_code != 200:
            raise RuntimeError("Sample comparison setup failed")

        for route in (
            "/", "/dashboard", "/projects", "/analysis", "/analysis/dependencies",
            "/analysis/functions", "/analysis/circular", "/risk", "/recommendations",
            "/graph", "/graph/file", "/graph/functions", "/impact", "/compare",
            "/history", "/reports", "/health", "/api/health", "/api/projects", "/api/diagnostics",
            "/api/analytics/blast-radius", "/api/analytics/regression-priority",
        ):
            if client.get(route).status_code != 200:
                raise RuntimeError(f"Smoke GET {route} failed")

        projects = client.get("/api/projects").get_json()["projects"]
        diag = client.get("/api/diagnostics").get_json()["diagnostics"]
        return {"ok": True, "project_count": len(projects), "file_count": diag["total_files"], "analytics_checked": True}


if __name__ == "__main__":
    out = run_smoke_verification()
    print(f"smoke_complete={out['ok']} project_count={out['project_count']} file_count={out['file_count']}")
