"""Tests for NetworkX dependency graph building and Cytoscape serialization."""

from pathlib import Path

from analyzer.analysis_engine import AnalysisEngine
from graph.graph_filter import filter_dependency_graph
from graph.graph_metrics import compute_graph_metrics
from graph.graph_serializer import serialize_to_cytoscape


def test_dependency_graph_metrics_and_cytoscape():
    sample_dir = Path(__file__).resolve().parent.parent / "sample_projects" / "ecommerce_app"
    analysis = AnalysisEngine().analyze_directory(sample_dir)
    graph = analysis["graph"]

    assert graph.number_of_nodes() == 6
    assert graph.in_degree("database.py") == 3  # app.py, models.py, services.py

    metrics = compute_graph_metrics(graph)
    assert metrics["top_hubs"][0]["file_path"] == "database.py"

    filtered = filter_dependency_graph(graph, filter_mode="direct", focus_file="database.py")
    assert set(filtered["graph"].nodes()) == {"database.py", "app.py", "models.py", "services.py"}

    cyto = serialize_to_cytoscape(filtered["graph"], roles=filtered["roles"])
    assert len(cyto["elements"]["nodes"]) == 4
    assert any(n["data"]["id"] == "database.py" and n["data"]["role"] == "selected" for n in cyto["elements"]["nodes"])
