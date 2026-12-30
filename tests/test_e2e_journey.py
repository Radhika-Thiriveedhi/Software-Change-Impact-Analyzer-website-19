"""End-to-end journey test from sample import to API overview and PDF verification."""

from services.export_verifier import verify_export_artifact
from services.report_service import ReportService


def test_full_impactscope_journey(app_factory):
    app = app_factory("e2e")
    c = app.test_client()
    assert c.post("/load-sample/ecommerce_app", follow_redirects=True).status_code == 200
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    imp = c.post(f"/api/impact/{pid}", json={"target_files": ["database.py"], "persist": True}).get_json()
    assert imp["impact"]["summary"]["direct_count"] >= 3
    assert c.post("/compare/sample-demo", follow_redirects=True).status_code == 200
    with app.app_context():
        meta = ReportService.generate_pdf_report(pid)
        assert verify_export_artifact(meta["file_path"])["valid"] is True


def test_portfolio_reflects_demo_projects(app_factory):
    c = app_factory("e2e2").test_client()
    c.post("/compare/sample-demo", follow_redirects=True)
    diag = c.get("/api/diagnostics").get_json()["diagnostics"]
    assert diag["total_projects"] == 2 and diag["total_files"] >= 10
