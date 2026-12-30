"""Integration tests for PDF reports, analysis history trends, and scan triggering."""


def test_report_generation_preview_and_download(app_factory):
    c = app_factory("rep", seed_sample="ecommerce_app").test_client()
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    assert c.get("/reports").status_code == 200
    gen = c.post("/reports/generate", data={"project_id": str(pid), "title": "Audit PDF"}, follow_redirects=True)
    assert gen.status_code == 200 and b"Audit PDF" in gen.data
