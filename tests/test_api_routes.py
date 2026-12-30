"""Integration tests for REST /api/* JSON endpoints."""


def test_api_health_and_projects_list(app_factory):
    client = app_factory("api1", seed_sample="ecommerce_app").test_client()
    h = client.get("/api/health").get_json()
    assert h["ok"] is True and h["portfolio"]["total_projects"] == 1
    prjs = client.get("/api/projects").get_json()
    assert prjs["ok"] is True and prjs["count"] == 1
