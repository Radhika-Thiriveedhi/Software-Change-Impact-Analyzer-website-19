"""Computes direct, indirect, and function-level change impact for modified files."""

from typing import Any

import networkx as nx

from analyzer.change_propagation_analyzer import trace_change_propagation
from analyzer.function_dependency_analyzer import find_affected_functions
from analyzer.reverse_dependency_analyzer import find_reverse_dependencies
from utils.constants import IMPACT_DIRECT, IMPACT_INDIRECT


def analyze_change_impact(
    graph: nx.DiGraph,
    target_files: list[str] | str,
    function_graph: nx.DiGraph | None = None,
    target_function: str | None = None,
) -> dict[str, Any]:
    """
    Analyze direct dependencies, indirect dependencies, and function-level blast radius
    when one or more source files (and optionally a specific function) are modified.
    """
    roots = [target_files] if isinstance(target_files, str) else [f for f in target_files if f]
    valid_roots = [r for r in roots if r in graph]

    if not valid_roots:
        return {
            "target_files": roots,
            "direct_affected": [],
            "indirect_affected": [],
            "all_affected": [],
            "affected_functions": [],
            "impact_records": [],
            "blast_radius_pct": 0.0,
            "summary": {
                "total_files": graph.number_of_nodes(),
                "direct_count": 0,
                "indirect_count": 0,
                "total_affected_count": 0,
                "affected_function_count": 0,
            },
        }

    prop = trace_change_propagation(graph, valid_roots)
    direct_files: list[str] = []
    indirect_files: list[str] = []
    impact_records: list[dict[str, Any]] = []

    # Collect function-level callers per root file
    fn_callers_all: list[dict[str, Any]] = []
    fn_callers_by_file: dict[str, list[str]] = {}
    if function_graph is not None:
        for root in valid_roots:
            callers = find_affected_functions(function_graph, root, target_function=target_function)
            fn_callers_all.extend(callers)
            for item in callers:
                fn_callers_by_file.setdefault(item["caller_file"], []).append(
                    f"{item['caller_function']} -> {item['callee_function']}"
                )

    for rec in prop["propagation_records"]:
        aff = rec["affected_file"]
        dist = rec["distance"]
        level = IMPACT_DIRECT if dist == 1 else IMPACT_INDIRECT
        if dist == 1:
            direct_files.append(aff)
        else:
            indirect_files.append(aff)

        imported = rec.get("imported_names") or []
        line_nums = rec.get("line_numbers") or []
        matched_fns = sorted(set(fn_callers_by_file.get(aff, [])))

        if dist == 1 and (matched_fns or imported):
            confidence = "high"
        elif dist == 1 or matched_fns:
            confidence = "medium"
        else:
            confidence = "low"

        if dist == 1:
            imp_detail = f" ({', '.join(imported[:4])})" if imported else ""
            line_detail = f" at line {line_nums[0]}" if line_nums else ""
            reason = f"Directly imports {rec['via_dependency']}{imp_detail}{line_detail}."
        else:
            reason = f"Indirect dependency ({dist} hops) via {' -> '.join(rec['propagation_path'])}."

        if matched_fns:
            reason += f" Calls affected symbol(s): {', '.join(matched_fns[:3])}."

        impact_records.append(
            {
                "affected_file_path": aff,
                "source_root": rec["source_root"],
                "impact_level": level,
                "distance": dist,
                "propagation_path": rec["propagation_path"],
                "affected_functions": matched_fns,
                "imported_names": imported,
                "confidence": confidence,
                "reason": reason,
            }
        )

    total_nodes = max(1, graph.number_of_nodes())
    all_affected = sorted(set(direct_files + indirect_files))
    blast_pct = round((len(all_affected) / total_nodes) * 100.0, 1)

    # Also expose reverse dependency overview for single root
    rev_overview = find_reverse_dependencies(graph, valid_roots[0]) if len(valid_roots) == 1 else {}

    return {
        "target_files": valid_roots,
        "target_function": target_function or "",
        "direct_affected": sorted(set(direct_files)),
        "indirect_affected": sorted(set(indirect_files)),
        "all_affected": all_affected,
        "affected_functions": fn_callers_all,
        "impact_records": impact_records,
        "blast_radius_pct": blast_pct,
        "reverse_overview": rev_overview,
        "summary": {
            "total_files": graph.number_of_nodes(),
            "direct_count": len(set(direct_files)),
            "indirect_count": len(set(indirect_files)),
            "total_affected_count": len(all_affected),
            "affected_function_count": len(fn_callers_all),
            "max_propagation_depth": prop["max_distance"],
        },
    }
