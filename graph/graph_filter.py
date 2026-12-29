"""Graph filtering utilities for direct, indirect, circular, and module-scoped views."""

from typing import Any

import networkx as nx

from analyzer.reverse_dependency_analyzer import find_reverse_dependencies


def filter_dependency_graph(
    graph: nx.DiGraph,
    filter_mode: str = "all",
    focus_file: str = "",
    module_prefix: str = "",
) -> dict[str, Any]:
    """
    Filter a NetworkX dependency DiGraph according to user UI controls.
    Returns filtered graph plus node role annotations for visual styling.
    """
    mode = (filter_mode or "all").strip().lower()
    roles: dict[str, str] = {}

    if mode == "circular":
        circ_edges = [(u, v) for u, v, d in graph.edges(data=True) if d.get("is_circular")]
        circ_nodes = {u for u, _ in circ_edges} | {v for _, v in circ_edges}
        sub = graph.edge_subgraph(circ_edges).copy() if circ_edges else nx.DiGraph()
        for n in circ_nodes:
            if n not in sub:
                sub.add_node(n, **graph.nodes[n])
            roles[n] = "circular"
        return {"graph": sub, "roles": roles, "mode": mode}

    if focus_file and focus_file in graph and mode in ("direct", "indirect", "module"):
        rev = find_reverse_dependencies(graph, focus_file)
        direct = set(rev["direct_dependents"])
        indirect = set(rev["indirect_dependents"])
        outgoing = set(graph.successors(focus_file))

        if mode == "direct":
            keep = {focus_file} | direct
        elif mode == "indirect":
            keep = {focus_file} | direct | indirect
        else:  # module neighborhood
            keep = {focus_file} | direct | indirect | outgoing

        sub = graph.subgraph(keep).copy()
        for n in sub.nodes():
            if n == focus_file:
                roles[n] = "selected"
            elif n in direct:
                roles[n] = "direct"
            elif n in indirect:
                roles[n] = "indirect"
            elif n in outgoing:
                roles[n] = "dependency"
            else:
                roles[n] = "normal"
        return {"graph": sub, "roles": roles, "mode": mode}

    if module_prefix:
        prefix = module_prefix.strip()
        keep = [
            n
            for n in graph.nodes()
            if n.startswith(prefix) or graph.nodes[n].get("package_name", "").startswith(prefix)
        ]
        sub = graph.subgraph(keep).copy()
        for n in sub.nodes():
            roles[n] = "normal"
        return {"graph": sub, "roles": roles, "mode": "module"}

    # Default: 'all' or 'local_only'
    sub = graph.copy()
    for n in sub.nodes():
        has_circ = any(
            d.get("is_circular")
            for _, _, d in list(sub.in_edges(n, data=True)) + list(sub.out_edges(n, data=True))
        )
        if has_circ:
            roles[n] = "circular"
        elif sub.in_degree(n) >= 3:
            roles[n] = "hub"
        else:
            roles[n] = "normal"

    if focus_file and focus_file in sub:
        rev = find_reverse_dependencies(sub, focus_file)
        roles[focus_file] = "selected"
        for d in rev["direct_dependents"]:
            roles[d] = "direct"
        for ind in rev["indirect_dependents"]:
            roles[ind] = "indirect"

    return {"graph": sub, "roles": roles, "mode": mode}
