"""Integration tests for main landing page, dashboard, and health check."""


def test_main_dashboard_and_health(app_factory):
    for sample in (None, "ecommerce_app"):
        c = app_factory(f"main_{sample}", seed_sample=sample).test_client()
        assert c.get("/").status_code == 200
        assert c.get("/dashboard").status_code == 200
        assert c.get("/health").get_json()["status"] == "ok"


def test_load_sample_route(app_factory):
    c = app_factory("smp").test_client()
    assert c.post("/load-sample/student_portal", follow_redirects=True).status_code == 200
    assert c.post("/load-sample/invalid_key", follow_redirects=True).status_code == 200
