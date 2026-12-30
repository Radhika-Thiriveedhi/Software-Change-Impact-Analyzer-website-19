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
