

def test_reverse_deps_layered():
    import networkx as nx
    from analyzer.reverse_dependency_analyzer import find_reverse_dependencies

    g = nx.DiGraph()
    g.add_edge("b.py", "a.py")
    g.add_edge("c.py", "b.py")
    res = find_reverse_dependencies(g, "a.py")
    assert res["direct_dependents"] == ["b.py"] and "c.py" in res["all_dependents"]


def test_reverse_deps_missing_node():
    import networkx as nx
    from analyzer.reverse_dependency_analyzer import find_reverse_dependencies

    res = find_reverse_dependencies(nx.DiGraph(), "missing.py")
    assert res["all_dependents"] == []


def test_module_index_resolution():
    from pathlib import Path
    from analyzer.module_resolver import ModuleResolver
    from scanner.project_scanner import scan_project_directory

    sample = Path(__file__).resolve().parent.parent / "sample_projects" / "ecommerce_app"
    files = scan_project_directory(sample)["files"]
    mr = ModuleResolver(files)
    res = mr.resolve_import("app.py", {"import_type": "import", "module": "models"})
    assert res[0]["target_path"] == "models.py"


def test_module_resolver_external_none():
    from analyzer.module_resolver import ModuleResolver

    mr = ModuleResolver([{"relative_path": "app.py"}])
    res = mr.resolve_import("app.py", {"import_type": "import", "module": "sqlite3"})
    assert res[0]["target_path"] == "" and res[0]["is_stdlib"] is True


def test_propagation_hop_distance():
    import networkx as nx
    from analyzer.change_propagation_analyzer import trace_change_propagation

    g = nx.DiGraph([("routes.py", "services.py"), ("services.py", "db.py")])
    prop = trace_change_propagation(g, ["db.py"])
    dists = {r["affected_file"]: r["distance"] for r in prop["propagation_records"]}
    assert dists["services.py"] == 1 and dists["routes.py"] == 2


def test_propagation_multi_root():
    import networkx as nx
    from analyzer.change_propagation_analyzer import trace_change_propagation

    g = nx.DiGraph([("api.py", "svc1.py"), ("api.py", "svc2.py")])
    prop = trace_change_propagation(g, ["svc1.py", "svc2.py"])
    assert len(prop["propagation_records"]) == 1 and prop["propagation_records"][0]["distance"] == 1


def test_classify_risk_tiers():
    from analyzer.risk_analyzer import classify_risk_level

    assert classify_risk_level(85.0) == "Critical"
    assert classify_risk_level(5.0) == "Low"


def test_analyze_risk_score_bounds():
    import networkx as nx
    from analyzer.risk_analyzer import analyze_risk

    g = nx.DiGraph([("a.py", "b.py")])
    res = analyze_risk(g, {"a.py": {"complexity_pressure": 90.0}, "b.py": {"complexity_pressure": 10.0}}, cycle_nodes={"a.py"})
    assert all(0.0 <= r["risk_score"] <= 100.0 for r in res["risk_results"])


def test_find_affected_functions_filter():
    from pathlib import Path
    from analyzer.analysis_engine import AnalysisEngine
    from analyzer.function_dependency_analyzer import find_affected_functions

    sample = Path(__file__).resolve().parent.parent / "sample_projects" / "ecommerce_app"
    ana = AnalysisEngine().analyze_directory(sample)
    callers = find_affected_functions(ana["function_graph"], "database.py", target_function="execute_query")
    assert len(callers) >= 2


def test_find_affected_functions_missing_safe():
    import networkx as nx
    from analyzer.function_dependency_analyzer import find_affected_functions

    assert find_affected_functions(nx.DiGraph(), "missing.py") == []


def test_engine_survives_syntax_error(tmp_path):
    from analyzer.analysis_engine import AnalysisEngine

    (tmp_path / "good.py").write_text("def ok():\n    return 1\n", encoding="utf-8")
    (tmp_path / "bad.py").write_text("def broken(:\n  return 2\n", encoding="utf-8")
    res = AnalysisEngine().analyze_directory(tmp_path)
    assert res["scan"]["stats"]["file_count"] == 2 and res["scan"]["stats"]["syntax_errors"] == 1


def test_engine_graph_nodes_match_files(tmp_path):
    from analyzer.analysis_engine import AnalysisEngine

    (tmp_path / "x.py").write_text("import y\n", encoding="utf-8")
    (tmp_path / "y.py").write_text("VALUE = 1\n", encoding="utf-8")
    res = AnalysisEngine().analyze_directory(tmp_path)
    assert res["graph"].number_of_nodes() == 2 and res["graph"].number_of_edges() == 1
