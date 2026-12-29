"""Integration tests for ReportLab PDF generation, CSV export, ZIP upload, and Flask UI routes."""

from pathlib import Path

import pytest

from app import create_app
from config import TestConfig
from utils.zip_extractor import create_zip_from_directory


@pytest.fixture()
def client(tmp_path: Path):
    class TempTestConfig(TestConfig):
        DATABASE_PATH = tmp_path / "test_impactscope.db"
        UPLOAD_FOLDER = tmp_path / "uploads"
        EXTRACTED_FOLDER = tmp_path / "extracted"
        REPORTS_FOLDER = tmp_path / "reports"
        INSTANCE_DIR = tmp_path

    app = create_app(TempTestConfig)
    with app.test_client() as test_client:
        yield test_client


def test_full_web_workflow_and_pdf_report_generation(client, tmp_path: Path):
    # 1. Landing & Dashboard render cleanly
    assert client.get("/").status_code == 200
    assert client.get("/dashboard").status_code == 200

    # 2. Load sample project via POST
    resp = client.post("/load-sample/ecommerce_app", follow_redirects=True)
    assert resp.status_code == 200
    assert b"Ecommerce Backend" in resp.data

    # 3. Upload a ZIP archive and verify extraction + scan progress
    sample_dir = Path(__file__).resolve().parent.parent / "sample_projects" / "student_portal"
    zip_file = create_zip_from_directory(sample_dir, tmp_path / "student_portal.zip")
    with zip_file.open("rb") as fh:
        upload_resp = client.post(
            "/upload",
            data={"project_zip": (fh, "student_portal.zip"), "project_name": "Portal Upload", "version_label": "v1.0"},
            content_type="multipart/form-data",
            follow_redirects=True,
        )
    assert upload_resp.status_code == 200
    assert b"Scan Completed" in upload_resp.data

    # 4. Verify core UI & JSON graph endpoints
    for url in (
        "/projects",
        "/projects/1",
        "/projects/1/files",
        "/analysis",
        "/analysis/dependencies",
        "/analysis/file?project_id=1&file=database.py",
        "/analysis/functions",
        "/analysis/circular?project_id=2",
        "/graph?project_id=1",
        "/graph/file?project_id=1&file=database.py",
        "/graph/functions?project_id=1",
        "/impact?project_id=1&file=database.py",
        "/risk?project_id=1",
        "/recommendations?project_id=1",
        "/history",
        "/reports",
        "/api/graph/1",
        "/api/graph/1/functions",
    ):
        page_resp = client.get(url)
        assert page_resp.status_code == 200, f"Unexpected status on {url}"

    # 5. Version comparison sample demo
    cmp_resp = client.post("/compare/sample-demo", follow_redirects=True)
    assert cmp_resp.status_code == 200
    assert b"Comparison:" in cmp_resp.data

    # 6. Generate & download ReportLab PDF + CSV + JSON
    gen_resp = client.post("/reports/generate", data={"project_id": "1"}, follow_redirects=True)
    assert gen_resp.status_code == 200
    assert b"Report Preview" in gen_resp.data

    pdf_resp = client.get("/reports/1/download")
    assert pdf_resp.status_code == 200
    assert pdf_resp.data.startswith(b"%PDF")

    csv_resp = client.get("/reports/1/export-csv")
    assert csv_resp.status_code == 200
    assert b"source_path,target_path" in csv_resp.data

    json_resp = client.get("/reports/1/export-json")
    assert json_resp.status_code == 200
    assert b"risk_results" in json_resp.data
