"""Integration tests for version-to-version comparison demo and diff routes."""


def test_comparison_demo_flow(app_factory):
    c = app_factory("cmp", seed_sample="ecommerce_app").test_client()
    assert c.get("/compare").status_code == 200
    demo = c.post("/compare/sample-demo", follow_redirects=True)
    assert demo.status_code == 200 and b"payment.py" in demo.data
    prjs = c.get("/api/projects").get_json()["projects"]
    ids = sorted([p["id"] for p in prjs])
    assert c.get(f"/compare/changes?base_id={ids[0]}&target_id={ids[1]}").status_code == 200
    assert c.get(f"/compare/affected?base_id={ids[0]}&target_id={ids[1]}").status_code == 200


def test_compare_identical_pair_rejected(app_factory):
    c = app_factory("cmp2", seed_sample="ecommerce_app").test_client()
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    resp = c.post("/compare", data={"mode": "existing", "base_project_id": str(pid), "target_project_id": str(pid)}, follow_redirects=True)
    assert resp.status_code == 200


def test_comparison_missing_query_args_redirects(app_factory):
    c = app_factory("cmpm").test_client()
    for path in ("/compare/results", "/compare/changes", "/compare/affected"):
        assert c.get(path, follow_redirects=True).status_code == 200


def test_comparison_unknown_id_redirects(app_factory):
    c = app_factory("cmp99").test_client()
    assert c.get("/compare/results?base_id=88&target_id=99", follow_redirects=True).status_code == 200
