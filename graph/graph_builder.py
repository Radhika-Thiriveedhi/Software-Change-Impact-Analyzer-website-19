"""Graph builder constructing file-level, single-file neighborhood, and function-level NetworkX graphs."""

from typing import Any

import networkx as nx

from analyzer.dependency_graph import build_dependency_graph
from analyzer.function_dependency_analyzer import build_function_dependency_graph
from analyzer.reverse_dependency_analyzer import find_reverse_dependencies


def build_project_graph(files: list[dict[str, Any]], dependencies: list[dict[str, Any]]) -> nx.DiGraph:
    """Build the full local file dependency graph for a project."""
    return build_dependency_graph(files, dependencies)


def build_file_neighborhood_graph(
    full_graph: nx.DiGraph,
    focus_file: str,
) -> dict[str, Any]:
    """
    Build a subgraph centered on `focus_file` showing:
    - Outgoing dependencies (files that `focus_file` imports)
    - Direct reverse dependents (distance 1)
    - Indirect reverse dependents (distance >= 2)
    """
    if focus_file not in full_graph:
        return {"graph": nx.DiGraph(), "roles": {}, "distances": {}}

    rev = find_reverse_dependencies(full_graph, focus_file)
    outgoing = set(full_graph.successors(focus_file))
    direct_in = set(rev["direct_dependents"])
    indirect_in = set(rev["indirect_dependents"])

    keep_nodes = {focus_file} | outgoing | direct_in | indirect_in
    subgraph = full_graph.subgraph(keep_nodes).copy()

    roles: dict[str, str] = {}
    for node in subgraph.nodes():
        if node == focus_file:
            roles[node] = "selected"
        elif node in direct_in:
            roles[node] = "direct"
        elif node in indirect_in:
            roles[node] = "indirect"
        elif node in outgoing:
            roles[node] = "dependency"
        else:
            roles[node] = "normal"

    return {
        "graph": subgraph,
        "roles": roles,
        "distances": rev.get("distances", {}),
        "outgoing": sorted(outgoing),
        "direct_dependents": sorted(direct_in),
        "indirect_dependents": sorted(indirect_in),
    }


def build_function_graph(
    files: list[dict[str, Any]],
    functions: list[dict[str, Any]],
    dependencies: list[dict[str, Any]],
) -> nx.DiGraph:
    """Build the function-level call graph for a project."""
    return build_function_dependency_graph(files, functions, dependencies)["graph"]
