"""Severity-weighted blast-radius tiering and portfolio criticality analytics."""

from __future__ import annotations

from typing import Any


def compute_blast_pressure_score(risk_rows: list[dict[str, Any]], cycle_count: int = 0) -> float:
    """Compute normalized 0..100 blast-radius pressure from high/critical risk and cycles."""
    if not risk_rows and cycle_count <= 0:
        return 0.0
    total = max(1, len(risk_rows))
    crit = sum(1 for r in risk_rows if r.get("risk_level") == "Critical")
    high = sum(1 for r in risk_rows if r.get("risk_level") == "High")
    max_risk = max((float(r.get("risk_score") or 0.0) for r in risk_rows), default=0.0)
    raw = (crit * 24.0 + high * 12.0) / total + max_risk * 0.45 + min(25.0, cycle_count * 7.5)
    return round(max(0.0, min(100.0, raw)), 2)


def classify_blast_tier(pressure: float) -> str:
    """Map blast pressure score to Containment Tier label."""
    if pressure >= 70.0:
        return "Isolated Quarantine Required"
    if pressure >= 45.0:
        return "Elevated Fan-In Exposure"
    if pressure >= 20.0:
        return "Moderate Coupling"
    return "Localized Safe"


def rank_critical_targets(risk_rows: list[dict[str, Any]], limit: int = 5) -> list[dict[str, Any]]:
    """Return modules ordered by downstream fan-in leverage and risk score."""
    ordered = sorted(
        risk_rows,
        key=lambda r: (-int(r.get("fan_in") or 0), -float(r.get("risk_score") or 0.0), r.get("file_path", "")),
    )
    return [
        {
            "file_path": r.get("file_path", ""),
            "fan_in": int(r.get("fan_in") or 0),
            "risk_score": round(float(r.get("risk_score") or 0.0), 2),
            "risk_level": r.get("risk_level", "Low"),
        }
        for r in ordered[: max(0, limit)]
    ]


def summarize_project_blast_profile(
    project: dict[str, Any],
    risk_rows: list[dict[str, Any]],
    cycle_count: int = 0,
) -> dict[str, Any]:
    """Summarize blast pressure, tier, and top hub targets for one project."""
    pressure = compute_blast_pressure_score(risk_rows, cycle_count=cycle_count)
    return {
        "project_id": project.get("id"),
        "project_name": project.get("name", ""),
        "version_label": project.get("version_label", "v1.0"),
        "pressure_score": pressure,
        "blast_tier": classify_blast_tier(pressure),
        "cycle_count": int(cycle_count),
        "top_targets": rank_critical_targets(risk_rows, limit=3),
    }


def summarize_portfolio_blast_radius(profiles: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate average pressure, max pressure, and quarantined project count."""
    if not profiles:
        return {"project_count": 0, "avg_pressure": 0.0, "max_pressure": 0.0, "elevated_count": 0}
    scores = [float(p.get("pressure_score") or 0.0) for p in profiles]
    elevated = sum(1 for s in scores if s >= 45.0)
    return {
        "project_count": len(profiles),
        "avg_pressure": round(sum(scores) / len(scores), 2),
        "max_pressure": round(max(scores), 2),
        "elevated_count": elevated,
    }


def format_blast_headline(summary: dict[str, Any]) -> str:
    """Format concise portfolio blast-radius posture headline."""
    cnt = int(summary.get("project_count") or 0)
    if cnt == 0:
        return "No analyzed projects yet."
    return (
        f"{cnt} project(s) analyzed · avg pressure {summary.get('avg_pressure', 0.0)} "
        f"· {summary.get('elevated_count', 0)} elevated exposure"
    )
