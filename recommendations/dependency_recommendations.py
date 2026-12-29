"""Dependency hygiene and circular import resolution recommendations."""

from typing import Any


def generate_dependency_recommendations(
    cycles: list[dict[str, Any]],
    risk_results: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Provide concrete fixes for circular imports and excessive outgoing coupling."""
    recs: list[dict[str, Any]] = []

    for cycle in cycles:
        chain = cycle.get("display", "")
        first_file = (cycle.get("chain") or [""])[0]
        recs.append(
            {
                "category": "Circular Import",
                "priority": "P0" if cycle.get("length", 2) >= 3 else "P1",
                "target_file": first_file,
                "title": f"Break {cycle.get('cycle_type', 'circular import')}: {chain}",
                "rationale": (
                    "Circular imports create fragile initialization order issues, complicate mocking, "
                    "and amplify unintended change propagation across modules."
                ),
                "action": (
                    "Extract shared types/constants into a neutral leaf module, apply dependency inversion, "
                    "or defer type-only imports behind `if TYPE_CHECKING:`."
                ),
            }
        )

    for item in risk_results or []:
        if int(item.get("fan_out", 0)) >= 5:
            recs.append(
                {
                    "category": "Coupling",
                    "priority": "P2",
                    "target_file": item["file_path"],
                    "title": f"Reduce fan-out coupling in {item['file_path']} ({item['fan_out']} imports)",
                    "rationale": "High outgoing dependency counts make this module sensitive to upstream edits.",
                    "action": "Split orchestration responsibilities into focused service modules or inject dependencies.",
                }
            )

    return recs
