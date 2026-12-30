"""Integration tests for HTML impact page and live JSON impact simulation."""


def test_impact_page_and_api_post(app_factory):
    c = app_factory("imp", seed_sample="ecommerce_app").test_client()
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    assert c.get(f"/impact?project_id={pid}&file=database.py").status_code == 200
    resp = c.post(f"/api/impact/{pid}", json={"target_files": ["database.py"], "target_function": "execute_query", "persist": True})
    assert resp.status_code == 200
    data = resp.get_json()
    assert "models.py" in data["impact"]["direct_affected"]


def test_impact_form_post(app_factory):
    c = app_factory("imp2", seed_sample="ecommerce_app").test_client()
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    resp = c.post(f"/impact?project_id={pid}", data={"project_id": str(pid), "target_files": ["database.py"]})
    assert resp.status_code == 200 and b"models.py" in resp.data


def test_api_impact_string_target_normalized(app_factory):
    c = app_factory("impstr", seed_sample="ecommerce_app").test_client()
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    res = c.post(f"/api/impact/{pid}", json={"target_files": "database.py"})
    assert res.status_code == 200 and res.get_json()["impact"]["summary"]["direct_count"] >= 3


def test_api_impact_empty_targets_zero(app_factory):
    c = app_factory("impemp", seed_sample="ecommerce_app").test_client()
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    res = c.post(f"/api/impact/{pid}", json={"target_files": []})
    assert res.status_code == 200 and res.get_json()["impact"]["blast_radius_pct"] == 0.0
