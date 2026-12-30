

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
