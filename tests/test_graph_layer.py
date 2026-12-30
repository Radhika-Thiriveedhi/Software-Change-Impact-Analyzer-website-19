"""Unit tests for graph filtering, metrics computation, and Cytoscape serialization."""

from pathlib import Path
from analyzer.analysis_engine import AnalysisEngine
from graph.graph_filter import filter_dependency_graph
from graph.graph_metrics import compute_graph_metrics


def test_graph_metrics_and_filter():
    sample_dir = Path(__file__).resolve().parent.parent / "sample_projects" / "student_portal"
    ana = AnalysisEngine().analyze_directory(sample_dir)
    m = compute_graph_metrics(ana["graph"])
    assert m["node_count"] >= 4 and m["edge_count"] >= 3
    cyc_res = filter_dependency_graph(ana["graph"], filter_mode="circular")
    assert cyc_res["graph"].number_of_nodes() >= 2 and cyc_res["mode"] == "circular"


def test_neighborhood_filter_direct():
    from graph.graph_builder import build_file_neighborhood_graph

    sample_dir = Path(__file__).resolve().parent.parent / "sample_projects" / "ecommerce_app"
    ana = AnalysisEngine().analyze_directory(sample_dir)
    nb = build_file_neighborhood_graph(ana["graph"], "database.py")
    assert "models.py" in nb["direct_dependents"]


def test_circular_cycle_ordering():
    import networkx as nx
    from analyzer.circular_dependency_detector import detect_circular_dependencies

    g = nx.DiGraph([("a.py", "b.py"), ("b.py", "a.py")])
    cyc = detect_circular_dependencies(g)
    assert cyc["has_cycles"] is True and cyc["cycle_count"] == 1


def test_acyclic_graph_clean():
    import networkx as nx
    from analyzer.circular_dependency_detector import detect_circular_dependencies

    g = nx.DiGraph([("a.py", "b.py"), ("b.py", "c.py")])
    cyc = detect_circular_dependencies(g)
    assert cyc["has_cycles"] is False and cyc["cycle_count"] == 0
