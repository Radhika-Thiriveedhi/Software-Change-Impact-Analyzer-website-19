"""Unit and Flask integration tests for analyzer.regression_priority."""

from analyzer.regression_priority import (
    audit_project_regression_priority,
    classify_verification_tier,
    compute_module_test_priority,
    format_project_audit_note,
    format_regression_headline,
    shortlist_priority_modules,
    summarize_portfolio_regression_priority,
)


def test_project_regression_endpoint_404(app_factory):
    assert app_factory("rp404").test_client().get("/api/projects/9999/regression-priority").status_code == 404


def test_priority_score_and_tiers():
    s = compute_module_test_priority(fan_in=5, complexity=10, in_cycle=True, risk_score=80.0)
    assert s >= 70.0 and classify_verification_tier(s) == "P0 Critical Smoke"
    assert classify_verification_tier(50.0) == "P1 Full Regression"
    assert classify_verification_tier(15.0) == "P2 Standard Coverage"


def test_shortlist_descending_order():
    res = shortlist_priority_modules([
        {"file_path": "low.py", "fan_in": 0, "complexity_score": 1, "risk_score": 5.0},
        {"file_path": "high.py", "fan_in": 6, "complexity_score": 12, "risk_score": 90.0, "cycle_involvement": 1},
    ], limit=1)
    assert len(res) == 1 and res[0]["file_path"] == "high.py"


def test_api_portfolio_regression_seeded(app_factory):
    c = app_factory("rp1", seed_sample="ecommerce_app").test_client()
    data = c.get("/api/analytics/regression-priority").get_json()
    assert data["ok"] is True and data["regression_summary"]["total_projects"] == 1


def test_api_single_project_regression(app_factory):
    c = app_factory("rp2", seed_sample="student_portal").test_client()
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    audit = c.get(f"/api/projects/{pid}/regression-priority").get_json()["audit"]
    assert audit["project_id"] == pid and audit["grade"] in {"A", "B", "C"}


def test_grade_c_on_cycles():
    audit = audit_project_regression_priority({"id": 1, "name": "CyclicApp"}, [], cycle_count=2)
    assert audit["grade"] == "C" and "Grade C" in format_project_audit_note(audit)


def test_grade_a_clean():
    audit = audit_project_regression_priority({"id": 2, "name": "CleanApp"}, [{"file_path": "a.py", "fan_in": 1, "complexity_score": 2, "risk_score": 10.0}], cycle_count=0)
    assert audit["grade"] == "A"


def test_regression_api_headers(app_factory):
    r = app_factory("rphdr", seed_sample="ecommerce_app").test_client().get("/api/analytics/regression-priority")
    assert r.headers.get("Cross-Origin-Opener-Policy") == "same-origin" and r.headers.get("X-Content-Type-Options") == "nosniff"


def test_empty_regression_api(app_factory):
    data = app_factory("rpemp").test_client().get("/api/analytics/regression-priority").get_json()
    assert data["regression_summary"]["total_projects"] == 0 and "No analyzed" in data["regression_summary"]["headline"]


def test_mixed_abc_portfolio_rollup():
    a = audit_project_regression_priority({"id": 1, "name": "A"}, [], cycle_count=0)
    b = audit_project_regression_priority({"id": 2, "name": "B"}, [], cycle_count=1)
    c = audit_project_regression_priority({"id": 3, "name": "C"}, [], cycle_count=2)
    rep = summarize_portfolio_regression_priority([a, b, c])
    assert rep["grade_counts"] == {"A": 1, "B": 1, "C": 1} and "Grades A:1 B:1 C:1" in format_regression_headline(rep)


def test_zero_limit_shortlist():
    assert shortlist_priority_modules([{"file_path": "a.py", "risk_score": 80.0}], limit=0) == []


def test_empty_summary_zeros():
    rep = summarize_portfolio_regression_priority([])
    assert rep["total_projects"] == 0 and rep["total_p0_modules"] == 0
