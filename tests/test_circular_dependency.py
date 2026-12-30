"""Tests for circular dependency detection on sample and synthetic graphs."""

from pathlib import Path

import networkx as nx

from analyzer.analysis_engine import AnalysisEngine
from analyzer.circular_dependency_detector import detect_circular_dependencies


def test_circular_dependency_detector_student_portal():
    sample_dir = Path(__file__).resolve().parent.parent / "sample_projects" / "student_portal"
    analysis = AnalysisEngine().analyze_directory(sample_dir)
    cycles = analysis["cycles"]

    assert cycles["has_cycles"] is True
    assert cycles["cycle_count"] >= 1
    assert "student.py" in cycles["cycle_nodes"]
    assert "attendance.py" in cycles["cycle_nodes"]


def test_circular_dependency_detector_acyclic_graph():
    g = nx.DiGraph()
    g.add_edge("routes.py", "services.py")
    g.add_edge("services.py", "database.py")
    res = detect_circular_dependencies(g)

    assert res["has_cycles"] is False
    assert res["cycle_count"] == 0

def test_regression_case_53_a():
    from pathlib import Path
    from analyzer.analysis_engine import AnalysisEngine
    d = Path(__file__).resolve().parent.parent / 'sample_projects' / 'student_portal'
    cyc = AnalysisEngine().analyze_directory(d)['cycles']
    assert cyc['has_cycles'] is True and len(cyc['cycles'][0]['chain']) >= 2

def test_regression_case_53_b():
    import networkx as nx
    from analyzer.circular_dependency_detector import detect_circular_dependencies
    assert detect_circular_dependencies(nx.DiGraph())['cycle_count'] == 0
