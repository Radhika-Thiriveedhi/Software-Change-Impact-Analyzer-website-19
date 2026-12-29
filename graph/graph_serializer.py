"""Serializes NetworkX dependency and function graphs into Cytoscape.js JSON elements."""

from typing import Any

import networkx as nx


def serialize_to_cytoscape(
    graph: nx.DiGraph,
    roles: dict[str, str] | None = None,
    risk_by_path: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Convert a file-dependency DiGraph into Cytoscape.js `nodes` and `edges` elements."""
    role_map = roles or {}
    risk_map = risk_by_path or {}

    nodes: list[dict[str, Any]] = []
    for node_id, attrs in sorted(graph.nodes(data=True)):
        in_deg = graph.in_degree(node_id)
        out_deg = graph.out_degree(node_id)
        risk_entry = risk_map.get(node_id, {})
        role = role_map.get(node_id, "normal")

        nodes.append(
            {
                "data": {
                    "id": node_id,
                    "label": attrs.get("file_name") or node_id.split("/")[-1],
                    "full_path": node_id,
                    "module_name": attrs.get("module_name", ""),
                    "package_name": attrs.get("package_name", ""),
                    "code_lines": int(attrs.get("code_lines", 0)),
                    "function_count": int(attrs.get("function_count", 0)),
                    "class_count": int(attrs.get("class_count", 0)),
                    "complexity": int(attrs.get("complexity_score", 1)),
                    "fan_in": in_deg,
                    "fan_out": out_deg,
                    "risk_score": float(risk_entry.get("risk_score", 0.0)),
                    "risk_level": risk_entry.get("risk_level", "Low"),
                    "role": role,
                    "size": min(66, 30 + in_deg * 5 + out_deg * 2),
                },
                "classes": f"role-{role}",
            }
        )

    edges: list[dict[str, Any]] = []
    for idx, (src, tgt, attrs) in enumerate(sorted(graph.edges(data=True))):
        is_circ = bool(attrs.get("is_circular", False))
        src_role = role_map.get(src, "normal")
        tgt_role = role_map.get(tgt, "normal")

        edge_role = "normal"
        if is_circ:
            edge_role = "circular"
        elif tgt_role == "selected" or (src_role == "direct" and tgt_role == "selected"):
            edge_role = "direct"
        elif src_role == "indirect" or tgt_role == "direct":
            edge_role = "indirect"

        imported_names = attrs.get("imported_names") or []
        edges.append(
            {
                "data": {
                    "id": f"e{idx}_{src}->{tgt}",
                    "source": src,
                    "target": tgt,
                    "weight": int(attrs.get("weight", 1)),
                    "imported_names": imported_names,
                    "line_numbers": attrs.get("line_numbers", []),
                    "import_types": attrs.get("import_types", []),
                    "label": ", ".join(imported_names[:2]) if imported_names else "imports",
                    "is_circular": is_circ,
                    "edge_role": edge_role,
                },
                "classes": f"edge-{edge_role}",
            }
        )

    return {
        "elements": {"nodes": nodes, "edges": edges},
        "stats": {
            "node_count": len(nodes),
            "edge_count": len(edges),
            "circular_edges": sum(1 for e in edges if e["data"]["is_circular"]),
        },
    }


def serialize_function_graph_to_cytoscape(
    function_graph: nx.DiGraph,
    focus_file: str = "",
) -> dict[str, Any]:
    """Convert a function-level call DiGraph into Cytoscape.js JSON elements."""
    sub = function_graph
    if focus_file:
        seed_nodes = [
            n for n, d in function_graph.nodes(data=True) if d.get("file_path") == focus_file
        ]
        keep = set(seed_nodes)
        for s in seed_nodes:
            keep.update(function_graph.predecessors(s))
            keep.update(function_graph.successors(s))
        sub = function_graph.subgraph(keep).copy() if keep else nx.DiGraph()

    nodes: list[dict[str, Any]] = []
    for node_id, attrs in sorted(sub.nodes(data=True)):
        file_path = attrs.get("file_path", "")
        in_deg = sub.in_degree(node_id)
        out_deg = sub.out_degree(node_id)
        role = "selected" if focus_file and file_path == focus_file else "normal"
        nodes.append(
            {
                "data": {
                    "id": node_id,
                    "label": attrs.get("qualified_name", node_id),
                    "file_path": file_path,
                    "line_start": int(attrs.get("line_start", 1)),
                    "complexity": int(attrs.get("complexity", 1)),
                    "fan_in": in_deg,
                    "fan_out": out_deg,
                    "role": role,
                    "size": min(58, 28 + in_deg * 4 + out_deg * 2),
                },
                "classes": f"role-{role}",
            }
        )

    edges: list[dict[str, Any]] = []
    for idx, (src, tgt, attrs) in enumerate(sorted(sub.edges(data=True))):
        edges.append(
            {
                "data": {
                    "id": f"fn_e{idx}",
                    "source": src,
                    "target": tgt,
                    "call_expr": attrs.get("call_expr", ""),
                    "label": "calls",
                },
                "classes": "edge-normal",
            }
        )

    return {
        "elements": {"nodes": nodes, "edges": edges},
        "stats": {"node_count": len(nodes), "edge_count": len(edges)},
    }
