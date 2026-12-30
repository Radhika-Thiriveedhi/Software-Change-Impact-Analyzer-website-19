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


def test_graph_json_export_format():
    import json
    import networkx as nx
    from graph.graph_exporter import export_dependencies_csv, export_graph_json

    g = nx.DiGraph()
    g.add_node("a.py", module_name="a", package_name="")
    g.add_node("b.py", module_name="b", package_name="")
    g.add_edge("a.py", "b.py", weight=1, imported_names=["fn"], import_types=["from"])
    parsed = json.loads(export_graph_json(g))
    assert "elements" in parsed or "nodes" in parsed
    csv_txt = export_dependencies_csv([{"source_path": "a.py", "target_path": "b.py", "target_module": "b", "import_type": "from", "is_local": 1, "line_number": 1}])
    assert "a.py" in csv_txt


def test_graph_serializer_roles():
    import networkx as nx
    from graph.graph_serializer import serialize_to_cytoscape

    g = nx.DiGraph([("a.py", "b.py")])
    out = serialize_to_cytoscape(g, roles={"a.py": "direct", "b.py": "selected"})
    assert len(out["elements"]["nodes"]) == 2 and len(out["elements"]["edges"]) == 1


def test_graphml_export_xml():
    import networkx as nx
    from graph.graph_exporter import export_graph_graphml

    g = nx.DiGraph()
    g.add_node("svc.py", module_name="svc", package_name="")
    g.add_node("db.py", module_name="db", package_name="")
    g.add_edge("svc.py", "db.py", weight=1, imported_names=["q"], import_types=["from"])
    xml_txt = export_graph_graphml(g)
    assert "graphml" in xml_txt and "svc.py" in xml_txt


def test_graph_filter_all_returns_copy():
    import networkx as nx
    from graph.graph_filter import filter_dependency_graph

    g = nx.DiGraph([("a.py", "b.py")])
    out = filter_dependency_graph(g, filter_mode="all")
    assert out["graph"].number_of_edges() == 1


def test_graph_metrics_components_count():
    import networkx as nx
    from graph.graph_metrics import compute_graph_metrics

    g = nx.DiGraph()
    g.add_edge("a.py", "b.py")
    g.add_node("isolated.py")
    m = compute_graph_metrics(g)
    assert m["node_count"] == 3 and m["connected_components"] == 2


def test_graph_metrics_empty_safe():
    import networkx as nx
    from graph.graph_metrics import compute_graph_metrics

    assert compute_graph_metrics(nx.DiGraph())["node_count"] == 0


def _load_ecom_analysis():
    from pathlib import Path
    from analyzer.analysis_engine import AnalysisEngine

    d = Path(__file__).resolve().parent.parent / "sample_projects" / "ecommerce_app"
    return AnalysisEngine().analyze_directory(d)


def test_filter_dependency_graph_direct():
    from graph.graph_filter import filter_dependency_graph

    fg = filter_dependency_graph(_load_ecom_analysis()["graph"], filter_mode="direct", focus_file="database.py")
    assert fg["graph"].number_of_nodes() >= 2


def test_filter_dependency_graph_indirect():
    from graph.graph_filter import filter_dependency_graph

    fg = filter_dependency_graph(_load_ecom_analysis()["graph"], filter_mode="indirect", focus_file="database.py")
    assert fg["graph"].number_of_nodes() >= 4
