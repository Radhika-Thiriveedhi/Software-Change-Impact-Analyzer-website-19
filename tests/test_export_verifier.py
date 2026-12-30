"""Tests verifying PDF, CSV, and JSON exported artifacts."""

from services.export_verifier import verify_export_artifact
from services.report_service import ReportService


def test_pdf_and_csv_exports_pass_verifier(app_factory, tmp_path):
    app = app_factory("exp", seed_sample="ecommerce_app")
    client = app.test_client()
    pid = client.get("/api/projects").get_json()["projects"][0]["id"]
    with app.app_context():
        meta = ReportService.generate_pdf_report(pid)
        res = verify_export_artifact(meta["file_path"])
        assert res["exists"] is True and res["valid"] is True and res["format"] == "pdf"
    csv_resp = client.get(f"/reports/{pid}/export-csv")
    assert csv_resp.status_code == 200
    csv_file = tmp_path / "deps.csv"
    csv_file.write_bytes(csv_resp.data)
    assert verify_export_artifact(csv_file)["valid"] is True


def test_missing_artifact_returns_false(tmp_path):
    res = verify_export_artifact(tmp_path / "missing.pdf")
    assert res["exists"] is False and res["valid"] is False


def test_json_export_validation_edges(tmp_path):
    good = tmp_path / "good.json"
    good.write_text('{"ok": true, "project": "demo"}', encoding="utf-8")
    assert verify_export_artifact(good)["valid"] is True
    bad = tmp_path / "bad.json"
    bad.write_text('{"unrelated": 1}', encoding="utf-8")
    assert verify_export_artifact(bad)["valid"] is False


def test_csv_export_header_only_valid(tmp_path):
    p = tmp_path / "hdr.csv"
    p.write_text("source_path,target_path\n", encoding="utf-8")
    assert verify_export_artifact(p)["valid"] is True
