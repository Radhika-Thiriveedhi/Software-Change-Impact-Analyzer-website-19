"""Unified engineering recommendation engine."""

from typing import Any

from recommendations.dependency_recommendations import generate_dependency_recommendations
from recommendations.risk_recommendations import generate_risk_recommendations
from recommendations.testing_recommendations import generate_testing_recommendations


def build_recommendations(
    risk_results: list[dict[str, Any]],
    cycles: list[dict[str, Any]],
    impact_records: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Aggregate, deduplicate, and priority-sort all engineering recommendations."""
    raw = (
        generate_dependency_recommendations(cycles, risk_results)
        + generate_risk_recommendations(risk_results)
        + generate_testing_recommendations(risk_results, impact_records=impact_records)
    )

    priority_rank = {"P0": 0, "P1": 1, "P2": 2, "P3": 3}
    seen: set[tuple[str, str]] = set()
    deduped: list[dict[str, Any]] = []
    for rec in raw:
        key = (rec["target_file"], rec["title"])
        if key not in seen:
            seen.add(key)
            deduped.append(rec)

    if not deduped:
        deduped.append(
            {
                "category": "Architecture Health",
                "priority": "P3",
                "target_file": "Project Root",
                "title": "Maintain modular boundaries and incremental unit test coverage",
                "rationale": "No circular dependencies or critical risk spikes were detected in the current snapshot.",
                "action": "Keep functions concise and continue comparing snapshots before release merges.",
            }
        )

    deduped.sort(key=lambda r: (priority_rank.get(r["priority"], 9), r["category"], r["target_file"]))
    return deduped
