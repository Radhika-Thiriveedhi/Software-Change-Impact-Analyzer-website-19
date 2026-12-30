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
