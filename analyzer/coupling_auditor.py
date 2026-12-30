"""Martin coupling stability and fan-in/fan-out audit helpers."""

from __future__ import annotations

from typing import Any


def compute_module_instability(fan_in: int, fan_out: int) -> float:
    """Calculate Martin Instability metric I = Ce / (Ca + Ce) rounded to 3 decimals."""
    total = max(0, int(fan_in)) + max(0, int(fan_out))
    if total == 0:
        return 0.0
    return round(int(fan_out) / total, 3)


def rank_high_coupling_modules(risk_rows: list[dict[str, Any]], limit: int = 5) -> list[dict[str, Any]]:
    """Return modules ordered by combined fan-in, fan-out, and risk score."""
    enriched = []
    for row in risk_rows:
        fi = int(row.get("fan_in") or 0)
        fo = int(row.get("fan_out") or 0)
        enriched.append(
            {
                "file_path": row.get("file_path", ""),
                "fan_in": fi,
                "fan_out": fo,
                "total_coupling": fi + fo,
                "instability": compute_module_instability(fi, fo),
                "risk_score": float(row.get("risk_score") or 0.0),
                "risk_level": row.get("risk_level", "Low"),
            }
        )
    enriched.sort(key=lambda x: (-x["total_coupling"], -x["risk_score"], x["file_path"]))
    return enriched[: max(0, limit)]
