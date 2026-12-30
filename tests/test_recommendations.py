"""Unit tests for testing, dependency, and risk recommendation generators."""

from recommendations.recommendation_engine import build_recommendations


def test_recommendations_prioritize_cycles_and_hotspots():
    risks = [{"file_path": "core.py", "risk_score": 88.0, "risk_level": "Critical", "fan_in": 4, "fan_out": 2, "complexity_score": 14, "cycle_involvement": 1}]
    cycles = [{"length": 2, "chain": ["a.py", "b.py"], "display": "a.py -> b.py", "cycle_type": "2-Module Cycle", "severity": "High"}]
    recs = build_recommendations(risk_results=risks, cycles=cycles, impact_records=[{"affected_file_path": "routes.py", "impact_level": "direct", "distance": 1, "reason": "Imports core"}])
    assert len(recs) >= 2 and any(r["priority"] in ("P0", "P1") for r in recs)


def test_recommendations_clean_safe():
    recs = build_recommendations(risk_results=[], cycles=[], impact_records=[])
    assert isinstance(recs, list)


def test_testing_recs_for_impacts():
    from recommendations.testing_recommendations import generate_testing_recommendations

    recs = generate_testing_recommendations(
        [{"file_path": "routes.py", "risk_score": 72.0, "risk_level": "High", "fan_in": 2, "fan_out": 2}],
        impact_records=[{"affected_file_path": "routes.py", "impact_level": "direct", "distance": 1, "reason": "Direct"}],
    )
    assert len(recs) >= 1
