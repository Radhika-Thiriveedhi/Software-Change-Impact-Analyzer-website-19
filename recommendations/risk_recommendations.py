"""Risk-focused refactoring and decoupling recommendations."""

from typing import Any


def generate_risk_recommendations(risk_results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Produce targeted engineering actions for high-risk and hotspot modules."""
    recs: list[dict[str, Any]] = []
    for item in risk_results:
        score = float(item.get("risk_score", 0.0))
        level = item.get("risk_level", "Low")
        path = item["file_path"]
        fan_in = int(item.get("fan_in", 0))
        fan_out = int(item.get("fan_out", 0))
        complexity = int(item.get("complexity_score", 1))

        if level in ("Critical", "High"):
            priority = "P0" if level == "Critical" else "P1"
            recs.append(
                {
                    "category": "Risk Mitigation",
                    "priority": priority,
                    "target_file": path,
                    "title": f"Stabilize high-risk module {path} (score {score})",
                    "rationale": (
                        f"Fan-in={fan_in}, Fan-out={fan_out}, Complexity={complexity}. "
                        "Changes here have a disproportionate blast radius across downstream dependents."
                    ),
                    "action": (
                        "Extract stable public interfaces or split business logic from data access "
                        "before modifying signatures; require dual code review on PRs touching this module."
                    ),
                }
            )
        elif complexity >= 18:
            recs.append(
                {
                    "category": "Complexity",
                    "priority": "P2",
                    "target_file": path,
                    "title": f"Reduce branching complexity in {path}",
                    "rationale": f"Module AST cyclomatic complexity reached {complexity}.",
                    "action": "Decompose multi-branch functions into smaller pure helpers with explicit unit tests.",
                }
            )
    return recs
