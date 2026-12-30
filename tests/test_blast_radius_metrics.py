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
