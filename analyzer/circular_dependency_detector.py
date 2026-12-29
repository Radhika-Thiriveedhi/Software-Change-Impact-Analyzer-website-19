"""Circular dependency detector using NetworkX cycle detection."""

from typing import Any

import networkx as nx


def detect_circular_dependencies(graph: nx.DiGraph, max_cycles: int = 100) -> dict[str, Any]:
    """
    Detect import cycles inside the dependency DiGraph.
    Returns explicit cycle chains (e.g. ['a.py', 'b.py', 'a.py']), participating nodes, and edge pairs.
    """
    cycles: list[dict[str, Any]] = []
    cycle_nodes: set[str] = set()
    cycle_edges: set[tuple[str, str]] = set()

    # Self-loops first
    for node in sorted(nx.nodes_with_selfloops(graph)):
        chain = [node, node]
        cycles.append(
            {
                "length": 1,
                "severity": "Medium",
                "cycle_type": "Self-import",
                "chain": chain,
                "display": f"{node} -> {node}",
            }
        )
        cycle_nodes.add(node)
        cycle_edges.add((node, node))

    # Multi-node cycles via simple_cycles
    for raw_cycle in nx.simple_cycles(graph):
        if len(raw_cycle) <= 1:
            continue
        if len(cycles) >= max_cycles:
            break
        # Rotate cycle so lexicographically smallest file starts it for deterministic output
        min_idx = min(range(len(raw_cycle)), key=lambda i: raw_cycle[i])
        rotated = raw_cycle[min_idx:] + raw_cycle[:min_idx]
        chain = rotated + [rotated[0]]
        length = len(rotated)
        severity = "High" if length == 2 else "Critical"
        cycle_type = "Mutual 2-file cycle" if length == 2 else f"{length}-module circular chain"

        cycles.append(
            {
                "length": length,
                "severity": severity,
                "cycle_type": cycle_type,
                "chain": chain,
                "display": " -> ".join(chain),
            }
        )
        for i in range(len(rotated)):
            u = rotated[i]
            v = rotated[(i + 1) % len(rotated)]
            cycle_nodes.add(u)
            cycle_nodes.add(v)
            cycle_edges.add((u, v))

    # Mark circular edges on graph in-place for downstream visualization
    for u, v, data in graph.edges(data=True):
        if (u, v) in cycle_edges:
            data["is_circular"] = True

    cycles.sort(key=lambda c: (c["length"], c["display"]))
    return {
        "has_cycles": len(cycles) > 0,
        "cycle_count": len(cycles),
        "cycles": cycles,
        "cycle_nodes": sorted(cycle_nodes),
        "cycle_edges": sorted(cycle_edges),
    }
