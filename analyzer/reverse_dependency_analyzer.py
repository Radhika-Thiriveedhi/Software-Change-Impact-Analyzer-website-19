"""Reverse dependency analyzer finding direct and transitive dependents of a module."""

from collections import deque
from typing import Any

import networkx as nx


def find_reverse_dependencies(graph: nx.DiGraph, target_file: str) -> dict[str, Any]:
    """
    Find all modules that depend on `target_file`.
    Direct dependents have edge `u -> target_file` (distance 1).
    Indirect dependents reach `target_file` through >= 2 hops.
    """
    if target_file not in graph:
        return {
            "target_file": target_file,
            "direct_dependents": [],
            "indirect_dependents": [],
            "all_dependents": [],
            "paths": {},
        }

    direct_set = {u for u in graph.predecessors(target_file) if u != target_file}
    visited: dict[str, int] = {target_file: 0}
    paths: dict[str, list[str]] = {target_file: [target_file]}

    queue: deque[str] = deque([target_file])
    while queue:
        current = queue.popleft()
        cur_dist = visited[current]
        for dependent in sorted(graph.predecessors(current)):
            if dependent not in visited:
                visited[dependent] = cur_dist + 1
                paths[dependent] = paths[current] + [dependent]
                queue.append(dependent)

    direct_list = sorted(direct_set)
    indirect_list = sorted(
        node for node, dist in visited.items() if dist >= 2 and node != target_file
    )

    return {
        "target_file": target_file,
        "direct_dependents": direct_list,
        "indirect_dependents": indirect_list,
        "all_dependents": sorted(node for node in visited if node != target_file),
        "distances": {k: v for k, v in visited.items() if k != target_file},
        "paths": {k: v for k, v in paths.items() if k != target_file},
    }
