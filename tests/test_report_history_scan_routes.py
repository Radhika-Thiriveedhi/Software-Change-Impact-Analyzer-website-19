"""Integration tests for PDF reports, analysis history trends, and scan triggering."""


def test_report_generation_preview_and_download(app_factory):
    c = app_factory("rep", seed_sample="ecommerce_app").test_client()
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    assert c.get("/reports").status_code == 200
    gen = c.post("/reports/generate", data={"project_id": str(pid), "title": "Audit PDF"}, follow_redirects=True)
    assert gen.status_code == 200 and b"Audit PDF" in gen.data


def test_scan_xhr_and_history_compare(app_factory):
    c = app_factory("scn", seed_sample="ecommerce_app").test_client()
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    res = c.post(f"/scan/{pid}/run", headers={"X-Requested-With": "XMLHttpRequest"})
    assert res.status_code == 200 and res.get_json()["status"] == "completed"
    res2 = c.post(f"/scan/{pid}/run", headers={"X-Requested-With": "XMLHttpRequest"})
    aid1 = res.get_json()["analysis_id"]
    aid2 = res2.get_json()["analysis_id"]
    assert c.get(f"/history?first_id={aid1}&second_id={aid2}").status_code == 200

def test_regression_case_51_a(app_factory):
    c = app_factory('hisf', seed_sample='ecommerce_app').test_client()
    pid = c.get('/api/projects').get_json()['projects'][0]['id']
    assert c.get(f'/history?project_id={pid}').status_code == 200

def test_regression_case_51_b(app_factory):
    c = app_factory('his404').test_client()
    assert c.get('/history?project_id=9999').status_code == 200


def test_missing_project_csv_redirects(app_factory):
    c = app_factory("csvmis").test_client()
    assert c.get("/reports/9999/export-csv", follow_redirects=True).status_code == 200


def test_report_html_download_roundtrip(app_factory):
    c = app_factory("rdown", seed_sample="ecommerce_app").test_client()
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    c.post("/reports/generate", data={"project_id": str(pid)}, follow_redirects=False)
    assert c.get("/reports/1/download").status_code == 200
