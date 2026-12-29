"""Risk-based testing recommendations prioritizing affected modules and functions."""

from typing import Any


def generate_testing_recommendations(
    risk_results: list[dict[str, Any]],
    impact_records: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Suggest which files and call paths should be tested first."""
    recs: list[dict[str, Any]] = []

    if impact_records:
        direct = [r for r in impact_records if r.get("impact_level") == "direct"]
        indirect = [r for r in impact_records if r.get("impact_level") == "indirect"]

        if direct:
            files_preview = ", ".join(r["affected_file_path"] for r in direct[:5])
            recs.append(
                {
                    "category": "Testing Priority",
                    "priority": "P0",
                    "target_file": direct[0]["affected_file_path"],
                    "title": f"Run unit & contract tests for {len(direct)} direct dependent module(s)",
                    "rationale": f"Direct import coupling detected in: {files_preview}.",
                    "action": (
                        "Execute targeted pytest modules covering direct callers first to catch "
                        "signature, return-type, or import-time breakages immediately."
                    ),
                }
            )
        if indirect:
            files_preview = ", ".join(r["affected_file_path"] for r in indirect[:5])
            recs.append(
                {
                    "category": "Regression Suite",
                    "priority": "P1",
                    "target_file": indirect[0]["affected_file_path"],
                    "title": f"Schedule integration smoke checks on {len(indirect)} indirect dependent(s)",
                    "rationale": f"Multi-hop propagation reaches: {files_preview}.",
                    "action": "Run end-to-end integration routes or workflow tests that exercise transitive call chains.",
                }
            )

    # Top hub modules by fan-in should always maintain high test coverage
    hubs = sorted(risk_results, key=lambda r: (-int(r.get("fan_in", 0)), -float(r.get("risk_score", 0))))
    for hub in hubs[:2]:
        if int(hub.get("fan_in", 0)) >= 2:
            recs.append(
                {
                    "category": "Test Coverage",
                    "priority": "P1",
                    "target_file": hub["file_path"],
                    "title": f"Lock down regression suite for hub module {hub['file_path']}",
                    "rationale": f"{hub['fan_in']} module(s) import {hub['file_path']} directly.",
                    "action": "Add boundary and schema regression tests for every exported symbol used by callers.",
                }
            )

    return recs
