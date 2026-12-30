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
