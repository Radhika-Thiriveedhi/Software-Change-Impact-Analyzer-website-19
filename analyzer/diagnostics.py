"""Portfolio-level architecture health and hotspot diagnostics."""

from __future__ import annotations

from typing import Any


def summarize_portfolio_health(projects: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute portfolio totals, average risk, and attention projects."""
    total = len(projects)
    total_files = sum(int(p.get("file_count") or 0) for p in projects)
    total_deps = sum(int(p.get("local_dep_count") or 0) for p in projects)
    risks = [float(p.get("latest_max_risk") or 0.0) for p in projects if p.get("latest_max_risk") is not None]
    avg_max_risk = round(sum(risks) / len(risks), 2) if risks else 0.0
    elevated = [p["name"] for p in projects if float(p.get("latest_max_risk") or 0.0) >= 60.0]
    return {
        "total_projects": total,
        "total_files": total_files,
        "total_local_dependencies": total_deps,
        "avg_max_risk": avg_max_risk,
        "elevated_projects": elevated,
        "elevated_count": len(elevated),
    }


def classify_dependency_density(node_count: int, edge_count: int) -> str:
    """Classify module dependency density cleanly for reporting."""
    if node_count <= 1:
        return "Isolated"
    possible = node_count * (node_count - 1)
    ratio = edge_count / max(1, possible)
    if ratio >= 0.45:
        return "Tightly Coupled"
    if ratio >= 0.2:
        return "Moderately Coupled"
    return "Modular"
