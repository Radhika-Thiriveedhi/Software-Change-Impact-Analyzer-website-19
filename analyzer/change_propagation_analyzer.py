"""Traces downstream change propagation chains from modified Python files."""

from collections import deque
from typing import Any

import networkx as nx


def trace_change_propagation(
    graph: nx.DiGraph,
    modified_files: list[str] | str,
    max_depth: int = 8,
) -> dict[str, Any]:
    """
    Trace how edits in `modified_files` propagate upstream along reverse import edges.
    In our graph, edge `dependent -> dependency` means `dependent` imports `dependency`.
    So when `dependency` changes, change flows to `dependent` (`graph.predecessors(node)`).
    """
    if isinstance(modified_files, str):
        roots = [modified_files]
    else:
        roots = [f for f in modified_files if f]

    valid_roots = [r for r in roots if r in graph]
    if not valid_roots:
        return {
            "roots": roots,
            "layers": {},
            "propagation_records": [],
            "max_distance": 0,
        }

    distances: dict[str, int] = {}
    paths: dict[str, list[str]] = {}
    root_origin: dict[str, str] = {}
    queue: deque[str] = deque()

    for root in valid_roots:
        distances[root] = 0
        paths[root] = [root]
        root_origin[root] = root
        queue.append(root)

    while queue:
        current = queue.popleft()
        cur_dist = distances[current]
        if cur_dist >= max_depth:
            continue
        for dependent in sorted(graph.predecessors(current)):
            if dependent not in distances:
                distances[dependent] = cur_dist + 1
                paths[dependent] = paths[current] + [dependent]
                root_origin[dependent] = root_origin[current]
                queue.append(dependent)

    layers: dict[int, list[str]] = {}
    records: list[dict[str, Any]] = []
    for node, dist in sorted(distances.items(), key=lambda kv: (kv[1], kv[0])):
        if dist == 0:
            continue
        layers.setdefault(dist, []).append(node)
        chain = paths[node]
        prev_node = chain[-2]
        edge_attrs = graph.get_edge_data(node, prev_node, default={})
        records.append(
            {
                "affected_file": node,
                "source_root": root_origin[node],
                "via_dependency": prev_node,
                "distance": dist,
                "propagation_path": chain,
                "imported_names": edge_attrs.get("imported_names", []),
                "line_numbers": edge_attrs.get("line_numbers", []),
            }
        )

    return {
        "roots": valid_roots,
        "layers": layers,
        "propagation_records": records,
        "max_distance": max(layers.keys()) if layers else 0,
    }
