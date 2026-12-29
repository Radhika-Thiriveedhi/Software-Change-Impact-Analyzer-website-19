"""NetworkX graph topology metrics and Pandas coupling centrality rankings."""

from typing import Any

import networkx as nx
import pandas as pd


def compute_graph_metrics(graph: nx.DiGraph) -> dict[str, Any]:
    """Compute structural graph metrics and per-module centrality scores."""
    node_count = graph.number_of_nodes()
    edge_count = graph.number_of_edges()

    if node_count == 0:
        return {
            "node_count": 0,
            "edge_count": 0,
            "density": 0.0,
            "connected_components": 0,
            "isolated_nodes": [],
            "top_hubs": [],
            "node_metrics": [],
        }

    density = round(float(nx.density(graph)), 4) if node_count > 1 else 0.0
    components = nx.number_weakly_connected_components(graph)
    isolated = sorted(nx.isolates(graph))

    betweenness = nx.betweenness_centrality(graph) if node_count > 1 else {n: 0.0 for n in graph.nodes()}
    try:
        pagerank = nx.pagerank(graph, alpha=0.85) if edge_count > 0 else {n: round(1.0 / node_count, 4) for n in graph.nodes()}
    except Exception:
        pagerank = {n: 0.0 for n in graph.nodes()}

    rows: list[dict[str, Any]] = []
    for node in sorted(graph.nodes()):
        in_deg = graph.in_degree(node)
        out_deg = graph.out_degree(node)
        rows.append(
            {
                "file_path": node,
                "in_degree": in_deg,
                "out_degree": out_deg,
                "total_degree": in_deg + out_deg,
                "betweenness": round(float(betweenness.get(node, 0.0)), 4),
                "pagerank": round(float(pagerank.get(node, 0.0)), 4),
                "complexity": int(graph.nodes[node].get("complexity_score", 1)),
            }
        )

    df = pd.DataFrame(rows)
    df_sorted = df.sort_values(by=["in_degree", "total_degree", "file_path"], ascending=[False, False, True])
    ordered_rows = df_sorted.to_dict(orient="records")

    return {
        "node_count": node_count,
        "edge_count": edge_count,
        "density": density,
        "connected_components": components,
        "isolated_nodes": isolated,
        "top_hubs": ordered_rows[:5],
        "node_metrics": ordered_rows,
    }
