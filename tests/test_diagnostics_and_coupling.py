"""Unit tests for portfolio diagnostics and Martin coupling instability."""

from analyzer.coupling_auditor import compute_module_instability, rank_high_coupling_modules
from analyzer.diagnostics import classify_dependency_density, summarize_portfolio_health


def test_martin_instability_and_ranking():
    assert compute_module_instability(0, 0) == 0.0
    assert compute_module_instability(3, 1) == 0.25
    ranked = rank_high_coupling_modules([
        {"file_path": "a.py", "fan_in": 1, "fan_out": 1, "risk_score": 20.0, "risk_level": "Low"},
        {"file_path": "b.py", "fan_in": 4, "fan_out": 2, "risk_score": 70.0, "risk_level": "High"},
    ], limit=1)
    assert len(ranked) == 1 and ranked[0]["file_path"] == "b.py" and ranked[0]["total_coupling"] == 6


def test_portfolio_health_and_density():
    assert classify_dependency_density(1, 0) == "Isolated"
    assert classify_dependency_density(5, 10) == "Tightly Coupled"
    assert classify_dependency_density(10, 5) == "Modular"
    res = summarize_portfolio_health([{"name": "App1", "file_count": 6, "local_dep_count": 9, "latest_max_risk": 65.0}])
    assert res["total_projects"] == 1 and res["elevated_count"] == 1 and res["avg_max_risk"] == 65.0


def test_coupling_auditor_tie_order():
    from analyzer.coupling_auditor import rank_high_coupling_modules

    ranked = rank_high_coupling_modules([
        {"file_path": "z.py", "fan_in": 2, "fan_out": 2, "risk_score": 50.0, "risk_level": "Medium"},
        {"file_path": "a.py", "fan_in": 2, "fan_out": 2, "risk_score": 50.0, "risk_level": "Medium"},
    ], limit=2)
    assert ranked[0]["file_path"] == "a.py"


def test_coupling_auditor_empty_safe():
    from analyzer.coupling_auditor import rank_high_coupling_modules

    assert rank_high_coupling_modules([], limit=5) == []


def test_density_moderate_band():
    from analyzer.diagnostics import classify_dependency_density

    assert classify_dependency_density(4, 3) == "Moderately Coupled"


def test_portfolio_health_empty_list():
    from analyzer.diagnostics import summarize_portfolio_health

    res = summarize_portfolio_health([])
    assert res["total_projects"] == 0 and res["avg_max_risk"] == 0.0
