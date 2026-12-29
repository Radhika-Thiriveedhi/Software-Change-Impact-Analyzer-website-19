"""Function-level cross-module call dependency analyzer."""

from collections import defaultdict
from typing import Any

import networkx as nx


def build_function_dependency_graph(
    files: list[dict[str, Any]],
    functions: list[dict[str, Any]],
    dependencies: list[dict[str, Any]],
) -> dict[str, Any]:
    """
    Build a directed graph of function/method call relationships across project files.
    Node IDs take the form `relative_path::qualified_name`.
    """
    call_graph = nx.DiGraph()

    funcs_by_file: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    funcs_by_short_name: dict[str, list[str]] = defaultdict(list)

    for fn in functions:
        rel_path = fn.get("relative_path") or ""
        qname = fn.get("qualified_name") or fn["name"]
        node_id = f"{rel_path}::{qname}"
        funcs_by_file[rel_path][qname] = fn
        funcs_by_file[rel_path].setdefault(fn["name"], fn)
        funcs_by_short_name[fn["name"]].append(node_id)

        call_graph.add_node(
            node_id,
            file_path=rel_path,
            name=fn["name"],
            qualified_name=qname,
            complexity=int(fn.get("complexity", 1)),
            line_start=int(fn.get("line_start", 1)),
            is_method=bool(fn.get("is_method")),
        )

    # Map local imports per source file -> symbol alias / module alias -> target file path
    import_symbol_map: dict[str, dict[str, str]] = defaultdict(dict)
    import_module_map: dict[str, dict[str, str]] = defaultdict(dict)

    for dep in dependencies:
        if not dep.get("is_local") or not dep.get("is_resolved"):
            continue
        src = dep["source_path"]
        tgt = dep.get("target_path") or ""
        if not tgt:
            continue
        mod_short = (dep.get("target_module") or "").split(".")[-1]
        if mod_short:
            import_module_map[src][mod_short] = tgt
        for sym in dep.get("imported_names") or []:
            if sym == "*":
                for fn_name in funcs_by_file.get(tgt, {}):
                    import_symbol_map[src][fn_name] = tgt
            else:
                import_symbol_map[src][sym] = tgt

    edge_details: list[dict[str, Any]] = []
    for fn in functions:
        src_path = fn.get("relative_path") or ""
        src_qname = fn.get("qualified_name") or fn["name"]
        src_node = f"{src_path}::{src_qname}"

        for call_expr in fn.get("calls") or []:
            target_node: str | None = None
            base_name = call_expr.split("(")[0].strip()

            # 1. `module.func` or `self.method`
            if "." in base_name:
                parts = base_name.split(".")
                prefix, attr = parts[0], parts[-1]
                if prefix in ("self", "cls") and fn.get("class_name"):
                    candidate_q = f"{fn['class_name']}.{attr}"
                    if candidate_q in funcs_by_file.get(src_path, {}):
                        target_node = f"{src_path}::{candidate_q}"
                elif prefix in import_module_map.get(src_path, {}):
                    tgt_file = import_module_map[src_path][prefix]
                    if attr in funcs_by_file.get(tgt_file, {}):
                        resolved_fn = funcs_by_file[tgt_file][attr]
                        target_node = f"{tgt_file}::{resolved_fn.get('qualified_name', attr)}"
                elif prefix in import_symbol_map.get(src_path, {}):
                    tgt_file = import_symbol_map[src_path][prefix]
                    candidate_q = f"{prefix}.{attr}"
                    if candidate_q in funcs_by_file.get(tgt_file, {}):
                        target_node = f"{tgt_file}::{candidate_q}"
            else:
                # 2. Direct call `func()` -> imported symbol or same-file function
                if base_name in import_symbol_map.get(src_path, {}):
                    tgt_file = import_symbol_map[src_path][base_name]
                    if base_name in funcs_by_file.get(tgt_file, {}):
                        resolved_fn = funcs_by_file[tgt_file][base_name]
                        target_node = f"{tgt_file}::{resolved_fn.get('qualified_name', base_name)}"
                elif base_name in funcs_by_file.get(src_path, {}):
                    resolved_fn = funcs_by_file[src_path][base_name]
                    target_node = f"{src_path}::{resolved_fn.get('qualified_name', base_name)}"

            if target_node and target_node != src_node and target_node in call_graph:
                if not call_graph.has_edge(src_node, target_node):
                    call_graph.add_edge(src_node, target_node, call_expr=call_expr)
                    edge_details.append(
                        {
                            "caller": src_node,
                            "callee": target_node,
                            "caller_file": src_path,
                            "callee_file": call_graph.nodes[target_node]["file_path"],
                            "call_expr": call_expr,
                        }
                    )

    return {
        "graph": call_graph,
        "edges": edge_details,
        "node_count": call_graph.number_of_nodes(),
        "edge_count": call_graph.number_of_edges(),
    }


def find_affected_functions(
    function_graph: nx.DiGraph,
    target_file: str,
    target_function: str | None = None,
) -> list[dict[str, Any]]:
    """Find caller functions across the codebase that invoke functions inside target_file."""
    target_nodes = [
        node
        for node, attrs in function_graph.nodes(data=True)
        if attrs.get("file_path") == target_file
        and (
            not target_function
            or attrs.get("name") == target_function
            or attrs.get("qualified_name") == target_function
        )
    ]

    affected: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for t_node in target_nodes:
        # Predecessors up to 2 hops in call graph
        for caller in function_graph.predecessors(t_node):
            key = (caller, t_node)
            if key in seen:
                continue
            seen.add(key)
            c_attrs = function_graph.nodes[caller]
            t_attrs = function_graph.nodes[t_node]
            affected.append(
                {
                    "caller_node": caller,
                    "caller_file": c_attrs.get("file_path", ""),
                    "caller_function": c_attrs.get("qualified_name", caller),
                    "callee_node": t_node,
                    "callee_file": t_attrs.get("file_path", ""),
                    "callee_function": t_attrs.get("qualified_name", t_node),
                    "line_start": c_attrs.get("line_start", 1),
                    "hop": 1,
                }
            )
    affected.sort(key=lambda item: (item["caller_file"], item["line_start"]))
    return affected
