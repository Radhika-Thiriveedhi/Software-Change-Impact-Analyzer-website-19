"""Integration tests for REST /api/* JSON endpoints."""


def test_api_health_and_projects_list(app_factory):
    client = app_factory("api1", seed_sample="ecommerce_app").test_client()
    h = client.get("/api/health").get_json()
    assert h["ok"] is True and h["portfolio"]["total_projects"] == 1
    prjs = client.get("/api/projects").get_json()
    assert prjs["ok"] is True and prjs["count"] == 1


def test_api_overview_and_404(app_factory):
    client = app_factory("api2", seed_sample="ecommerce_app").test_client()
    pid = client.get("/api/projects").get_json()["projects"][0]["id"]
    ov = client.get(f"/api/projects/{pid}/overview").get_json()
    assert ov["ok"] is True and ov["file_count"] >= 5 and len(ov["top_coupling"]) >= 1
    assert client.get("/api/projects/9999/overview").status_code == 404
    assert client.get("/api/diagnostics").get_json()["ok"] is True


def test_api_impact_unknown_file_safe(app_factory):
    c = app_factory("api_uk", seed_sample="ecommerce_app").test_client()
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    res = c.post(f"/api/impact/{pid}", json={"target_files": ["nonexistent.py"]})
    assert res.status_code == 200 and res.get_json()["impact"]["summary"]["total_affected_count"] == 0


def test_api_projects_empty_state(app_factory):
    c = app_factory("api_emp").test_client()
    assert c.get("/api/projects").get_json()["count"] == 0


def test_api_multiple_projects_present(app_factory):
    c = app_factory("apim").test_client()
    c.post("/load-sample/ecommerce_app", follow_redirects=True)
    c.post("/load-sample/student_portal", follow_redirects=True)
    data = c.get("/api/projects").get_json()
    assert data["count"] == 2 and c.get("/api/diagnostics").get_json()["diagnostics"]["total_projects"] == 2


def test_api_overview_top_coupling_sorted(app_factory):
    c = app_factory("apisrt", seed_sample="ecommerce_app").test_client()
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    top = c.get(f"/api/projects/{pid}/overview").get_json()["top_coupling"]
    assert all(top[i]["total_coupling"] >= top[i + 1]["total_coupling"] for i in range(len(top) - 1))


def test_api_graph_payload_metadata(app_factory):
    c = app_factory("apig", seed_sample="ecommerce_app").test_client()
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    payload = c.get(f"/api/graph/{pid}?filter=all").get_json()
    assert len(payload["elements"]["edges"]) >= 4


def test_api_function_graph_payload(app_factory):
    c = app_factory("apifg", seed_sample="ecommerce_app").test_client()
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    fn_payload = c.get(f"/api/graph/{pid}/functions").get_json()
    assert "elements" in fn_payload and "edges_table" in fn_payload
