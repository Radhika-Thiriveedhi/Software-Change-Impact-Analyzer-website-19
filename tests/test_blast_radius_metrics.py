"""Unit and API integration tests for analyzer.blast_radius_metrics."""

from analyzer.blast_radius_metrics import (
    classify_blast_tier,
    compute_blast_pressure_score,
    format_blast_headline,
    rank_critical_targets,
    summarize_portfolio_blast_radius,
    summarize_project_blast_profile,
)


def test_blast_headline_empty_and_populated():
    assert "No analyzed" in format_blast_headline({"project_count": 0})
    msg = format_blast_headline({"project_count": 3, "avg_pressure": 38.5, "elevated_count": 1})
    assert "3 project(s)" in msg and "1 elevated" in msg


def test_api_project_blast_missing_404(app_factory):
    c = app_factory("bl404").test_client()
    assert c.get("/api/projects/9999/blast-radius").status_code == 404


def test_pressure_score_clamping():
    assert compute_blast_pressure_score([], cycle_count=0) == 0.0
    high = compute_blast_pressure_score([{"risk_level": "Critical", "risk_score": 95.0, "fan_in": 5}], cycle_count=4)
    assert 45.0 <= high <= 100.0


def test_blast_tier_boundaries():
    assert classify_blast_tier(75.0) == "Isolated Quarantine Required"
    assert classify_blast_tier(50.0) == "Elevated Fan-In Exposure"
    assert classify_blast_tier(25.0) == "Moderate Coupling"
    assert classify_blast_tier(10.0) == "Localized Safe"


def test_api_portfolio_blast_seeded(app_factory):
    c = app_factory("blp").test_client()
    c.post("/load-sample/ecommerce_app", follow_redirects=True)
    res = c.get("/api/analytics/blast-radius").get_json()
    assert res["ok"] is True and res["blast_analytics"]["project_count"] == 1


def test_api_single_project_blast_profile(app_factory):
    c = app_factory("bls", seed_sample="student_portal").test_client()
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    prof = c.get(f"/api/projects/{pid}/blast-radius").get_json()["profile"]
    assert prof["project_id"] == pid and prof["cycle_count"] >= 1


def test_empty_portfolio_blast_summary():
    out = summarize_portfolio_blast_radius([])
    assert out["project_count"] == 0 and out["max_pressure"] == 0.0


def test_rank_critical_targets_sorting():
    ranked = rank_critical_targets([
        {"file_path": "a.py", "fan_in": 1, "risk_score": 40.0},
        {"file_path": "b.py", "fan_in": 4, "risk_score": 60.0},
    ], limit=1)
    assert len(ranked) == 1 and ranked[0]["file_path"] == "b.py"


def test_blast_analytics_security_headers(app_factory):
    c = app_factory("blhdr", seed_sample="ecommerce_app").test_client()
    r = c.get("/api/analytics/blast-radius")
    assert r.headers.get("Cross-Origin-Opener-Policy") == "same-origin"
    assert r.headers.get("X-Content-Type-Options") == "nosniff"


def test_project_blast_xfo_header(app_factory):
    c = app_factory("blxfo", seed_sample="ecommerce_app").test_client()
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    assert c.get(f"/api/projects/{pid}/blast-radius").headers.get("X-Frame-Options") == "SAMEORIGIN"


def test_mixed_portfolio_pressure_rollup():
    p1 = summarize_project_blast_profile({"id": 1, "name": "LowApp"}, [{"file_path": "a.py", "risk_level": "Low", "risk_score": 10.0}], cycle_count=0)
    p2 = summarize_project_blast_profile({"id": 2, "name": "RiskyApp"}, [{"file_path": "b.py", "risk_level": "Critical", "risk_score": 90.0}], cycle_count=3)
    rep = summarize_portfolio_blast_radius([p1, p2])
    assert rep["project_count"] == 2 and rep["elevated_count"] == 1 and rep["max_pressure"] >= 45.0


def test_project_profile_empty_risks():
    prof = summarize_project_blast_profile({"id": 7, "name": "Empty"}, [], cycle_count=0)
    assert prof["blast_tier"] == "Localized Safe" and prof["top_targets"] == []


def test_zero_limit_target_ranking():
    assert rank_critical_targets([{"file_path": "a.py", "fan_in": 3, "risk_score": 50.0}], limit=0) == []
