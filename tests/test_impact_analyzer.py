"""Tests for direct, indirect, propagation, and function-level impact analysis."""

from pathlib import Path

from analyzer.analysis_engine import AnalysisEngine
from analyzer.impact_analyzer import analyze_change_impact


def test_impact_analyzer_direct_and_indirect_dependents():
    sample_dir = Path(__file__).resolve().parent.parent / "sample_projects" / "ecommerce_app"
    analysis = AnalysisEngine().analyze_directory(sample_dir)

    impact = analyze_change_impact(
        graph=analysis["graph"],
        target_files="database.py",
        function_graph=analysis["function_graph"],
        target_function="execute_query",
    )

    assert set(impact["direct_affected"]) == {"app.py", "models.py", "services.py"}
    assert "routes.py" in impact["indirect_affected"]
    assert impact["summary"]["affected_function_count"] >= 2
    assert impact["blast_radius_pct"] > 50.0
