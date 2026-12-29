"""Graph export utilities supporting JSON, GraphML, and Pandas CSV dependency tables."""

import io
import json
from typing import Any

import networkx as nx
import pandas as pd

from graph.graph_serializer import serialize_to_cytoscape


def export_graph_json(graph: nx.DiGraph, roles: dict[str, str] | None = None) -> str:
    """Export Cytoscape-formatted dependency graph as pretty JSON."""
    payload = serialize_to_cytoscape(graph, roles=roles)
    return json.dumps(payload, indent=2)


def export_graph_graphml(graph: nx.DiGraph) -> str:
    """Export a clean GraphML representation of the dependency graph."""
    clean = nx.DiGraph()
    for node, attrs in graph.nodes(data=True):
        clean.add_node(
            node,
            module_name=str(attrs.get("module_name", "")),
            code_lines=int(attrs.get("code_lines", 0)),
            complexity_score=int(attrs.get("complexity_score", 1)),
        )
    for src, tgt, attrs in graph.edges(data=True):
        clean.add_edge(
            src,
            tgt,
            weight=int(attrs.get("weight", 1)),
            imported_names=",".join(attrs.get("imported_names", [])),
            is_circular=bool(attrs.get("is_circular", False)),
        )
    buffer = io.BytesIO()
    nx.write_graphml(clean, buffer)
    return buffer.getvalue().decode("utf-8")


def export_dependencies_csv(dependencies: list[dict[str, Any]]) -> str:
    """Export dependency edges using Pandas to a clean CSV string."""
    if not dependencies:
        df = pd.DataFrame(
            columns=[
                "source_path",
                "target_path",
                "target_module",
                "import_type",
                "imported_names",
                "line_number",
                "is_local",
                "is_resolved",
                "is_circular",
            ]
        )
    else:
        rows = [
            {
                "source_path": d.get("source_path", ""),
                "target_path": d.get("target_path", ""),
                "target_module": d.get("target_module", ""),
                "import_type": d.get("import_type", ""),
                "imported_names": ", ".join(d.get("imported_names", [])),
                "line_number": d.get("line_number", 1),
                "is_local": bool(d.get("is_local", False)),
                "is_resolved": bool(d.get("is_resolved", False)),
                "is_circular": bool(d.get("is_circular", False)),
            }
            for d in dependencies
        ]
        df = pd.DataFrame(rows)
    return df.to_csv(index=False)
