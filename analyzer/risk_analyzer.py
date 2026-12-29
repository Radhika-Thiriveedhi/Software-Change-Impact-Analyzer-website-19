"""Deterministic rule-based risk & hotspot scoring engine."""

from typing import Any

import networkx as nx

from analyzer.reverse_dependency_analyzer import find_reverse_dependencies
from utils.constants import RISK_LEVELS, RISK_WEIGHTS


def classify_risk_level(score: float) -> str:
    """Map numeric risk score (0-100) into Critical / High / Medium / Low."""
    for threshold, label in RISK_LEVELS:
        if score >= threshold:
            return label
    return "Low"


def analyze_risk(
    graph: nx.DiGraph,
    complexity_by_path: dict[str, dict[str, Any]],
    cycle_nodes: set[str] | list[str] | None = None,
    change_counts: dict[str, int] | None = None,
) -> dict[str, Any]:
    """
    Calculate transparent per-file risk scores (0-100) based on:
    - Blast radius / fan-in (direct + indirect reverse dependents)
    - Outgoing coupling / fan-out
    - Cyclomatic complexity pressure
    - Circular dependency participation
    - Historical change frequency (hotspot detection)
    """
    cycle_set = set(cycle_nodes or [])
    changes_map = change_counts or {}
    total_nodes = max(1, graph.number_of_nodes())

    results: list[dict[str, Any]] = []
    for node in sorted(graph.nodes()):
        fan_in = graph.in_degree(node)
        fan_out = graph.out_degree(node)
        rev = find_reverse_dependencies(graph, node)
        transitive_reach = len(rev["all_dependents"])

        comp_info = complexity_by_path.get(node, {})
        comp_pressure = float(comp_info.get("complexity_pressure", 10.0))
        module_complexity = int(comp_info.get("module_complexity", 1))
        in_cycle = 1 if node in cycle_set else 0
        change_freq = int(changes_map.get(node, 0))

        # Normalize individual drivers onto 0..100 scale
        denom_reach = max(1, total_nodes - 1)
        fan_in_score = min(
            100.0,
            ((fan_in * 1.4 + transitive_reach * 0.6) / denom_reach) * 100.0,
        )
        fan_out_score = min(100.0, (fan_out / max(3, denom_reach)) * 100.0)
        complexity_norm = min(100.0, comp_pressure)
        circular_norm = 100.0 if in_cycle else 0.0
        change_norm = min(100.0, change_freq * 25.0)

        weighted = (
            fan_in_score * RISK_WEIGHTS["fan_in"]
            + complexity_norm * RISK_WEIGHTS["complexity"]
            + fan_out_score * RISK_WEIGHTS["fan_out"]
            + circular_norm * RISK_WEIGHTS["circular"]
            + change_norm * RISK_WEIGHTS["change_frequency"]
        )
        risk_score = round(min(100.0, max(2.0, weighted)), 2)
        risk_level = classify_risk_level(risk_score)

        reasons: list[str] = []
        if fan_in >= 2 or transitive_reach >= 3:
            reasons.append(f"High blast radius ({fan_in} direct, {transitive_reach} total dependents)")
        if in_cycle:
            reasons.append("Participates in circular import cycle")
        if comp_pressure >= 45:
            reasons.append(f"Elevated cyclomatic complexity ({module_complexity})")
        if fan_out >= 3:
            reasons.append(f"Coupled to {fan_out} local modules")
        if change_freq >= 2:
            reasons.append(f"Modified across {change_freq} tracked snapshots (hotspot)")
        if not reasons:
            reasons.append("Low coupling and clean complexity profile")

        results.append(
            {
                "file_path": node,
                "risk_score": risk_score,
                "risk_level": risk_level,
                "fan_in": fan_in,
                "fan_out": fan_out,
                "transitive_dependents": transitive_reach,
                "complexity_score": module_complexity,
                "cycle_involvement": in_cycle,
                "change_frequency": change_freq,
                "is_hotspot": risk_score >= 50.0 or (fan_in >= 2 and change_freq >= 1),
                "factors": {
                    "fan_in_component": round(fan_in_score, 1),
                    "complexity_component": round(complexity_norm, 1),
                    "fan_out_component": round(fan_out_score, 1),
                    "circular_component": round(circular_norm, 1),
                    "change_component": round(change_norm, 1),
                    "reasons": reasons,
                },
            }
        )

    results.sort(key=lambda item: (-item["risk_score"], item["file_path"]))
    high_or_critical = [r for r in results if r["risk_level"] in ("High", "Critical")]
    avg_risk = round(sum(r["risk_score"] for r in results) / len(results), 2) if results else 0.0
    max_risk = max((r["risk_score"] for r in results), default=0.0)

    return {
        "risk_results": results,
        "by_path": {r["file_path"]: r for r in results},
        "high_risk_count": len(high_or_critical),
        "avg_risk_score": avg_risk,
        "max_risk_score": max_risk,
        "hotspots": [r for r in results if r["is_hotspot"]],
    }
