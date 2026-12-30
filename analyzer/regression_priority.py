"""Regression test suite prioritization & verification readiness engine."""

from __future__ import annotations

from typing import Any


def compute_module_test_priority(fan_in: int, complexity: int, in_cycle: bool, risk_score: float) -> float:
    """Compute 0..100 verification urgency score for test suite selection."""
    cycle_bonus = 18.0 if in_cycle else 0.0
    score = min(100.0, float(risk_score) * 0.6 + float(fan_in) * 6.0 + float(complexity) * 1.4 + cycle_bonus)
    return round(max(0.0, score), 2)


def classify_verification_tier(priority_score: float) -> str:
    """Map verification urgency score to Tier label (P0/P1/P2)."""
    if priority_score >= 70.0:
        return "P0 Critical Smoke"
    if priority_score >= 40.0:
        return "P1 Full Regression"
    return "P2 Standard Coverage"


def shortlist_priority_modules(risk_rows: list[dict[str, Any]], limit: int = 5) -> list[dict[str, Any]]:
    """Rank modules by calculated regression testing priority descending."""
    items = []
    for row in risk_rows:
        fi = int(row.get("fan_in") or 0)
        comp = int(row.get("complexity_score") or 1)
        cyc = bool(row.get("cycle_involvement"))
        rscore = float(row.get("risk_score") or 0.0)
        pscore = compute_module_test_priority(fi, comp, cyc, rscore)
        items.append(
            {
                "file_path": row.get("file_path", ""),
                "priority_score": pscore,
                "tier": classify_verification_tier(pscore),
            }
        )
    items.sort(key=lambda x: (-x["priority_score"], x["file_path"]))
    return items[: max(0, limit)]


def audit_project_regression_priority(
    project: dict[str, Any],
    risk_rows: list[dict[str, Any]],
    cycle_count: int = 0,
) -> dict[str, Any]:
    """Audit regression verification focus and Grade (A/B/C) for one project."""
    ranked = shortlist_priority_modules(risk_rows, limit=5)
    p0_count = sum(1 for item in ranked if item["tier"].startswith("P0"))
    if p0_count >= 2 or cycle_count >= 2:
        grade = "C"
    elif p0_count == 1 or cycle_count == 1:
        grade = "B"
    else:
        grade = "A"
    return {
        "project_id": project.get("id"),
        "project_name": project.get("name", ""),
        "grade": grade,
        "p0_module_count": p0_count,
        "cycle_count": int(cycle_count),
        "shortlist": ranked,
    }


def format_project_audit_note(audit: dict[str, Any]) -> str:
    """Return human-readable summary of project regression verification grade."""
    return f"{audit.get('project_name', 'Project')}: Grade {audit.get('grade', 'A')} ({audit.get('p0_module_count', 0)} P0 target(s))"


def summarize_portfolio_regression_priority(audits: list[dict[str, Any]]) -> dict[str, Any]:
    """Roll up portfolio regression grades and P0 module counts."""
    grades = {"A": 0, "B": 0, "C": 0}
    total_p0 = 0
    for a in audits:
        g = a.get("grade", "A")
        grades[g] = grades.get(g, 0) + 1
        total_p0 += int(a.get("p0_module_count") or 0)
    return {"total_projects": len(audits), "grade_counts": grades, "total_p0_modules": total_p0}


def format_regression_headline(summary: dict[str, Any]) -> str:
    """Format concise portfolio regression priority headline."""
    total = int(summary.get("total_projects") or 0)
    if total == 0:
        return "No analyzed projects available for regression prioritization."
    g = summary.get("grade_counts", {})
    return f"{total} project(s) · Grades A:{g.get('A', 0)} B:{g.get('B', 0)} C:{g.get('C', 0)} · {summary.get('total_p0_modules', 0)} P0 target(s)"
