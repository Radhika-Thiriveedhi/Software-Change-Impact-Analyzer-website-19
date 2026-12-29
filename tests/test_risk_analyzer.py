"""Tests for deterministic risk scoring and hotspot identification."""

from pathlib import Path

from analyzer.analysis_engine import AnalysisEngine
from analyzer.risk_analyzer import classify_risk_level


def test_risk_classification_bands():
    assert classify_risk_level(82.0) == "Critical"
    assert classify_risk_level(60.0) == "High"
    assert classify_risk_level(35.0) == "Medium"
    assert classify_risk_level(10.0) == "Low"


def test_risk_analyzer_ranks_hub_and_cycle_modules_higher():
    student_dir = Path(__file__).resolve().parent.parent / "sample_projects" / "student_portal"
    analysis = AnalysisEngine().analyze_directory(student_dir)
    by_path = analysis["risk"]["by_path"]

    assert by_path["student.py"]["cycle_involvement"] == 1
    assert by_path["attendance.py"]["cycle_involvement"] == 1
    assert by_path["student.py"]["risk_score"] > by_path["main.py"]["risk_score"]
