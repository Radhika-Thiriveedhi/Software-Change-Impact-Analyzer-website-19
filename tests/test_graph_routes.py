"""Integration tests for interactive graph views and Cytoscape JSON APIs."""


def test_graph_views_and_apis(app_factory):
    c = app_factory("grp", seed_sample="ecommerce_app").test_client()
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    for p in ("/graph", "/graph/file", "/graph/functions", f"/api/graph/{pid}", f"/api/graph/{pid}/functions"):
        assert c.get(p).status_code == 200
    data = c.get(f"/api/graph/{pid}").get_json()
    assert "elements" in data and len(data["elements"]["nodes"]) >= 5
