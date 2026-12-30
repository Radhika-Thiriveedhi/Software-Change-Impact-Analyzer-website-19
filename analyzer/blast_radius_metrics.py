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
