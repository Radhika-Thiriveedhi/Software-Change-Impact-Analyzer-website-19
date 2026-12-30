# Regression Suite Prioritization

Implemented in `analyzer/regression_priority.py` and exposed at `/api/analytics/regression-priority`.

## Verification Tiers

- **P0 Critical Smoke** (`>= 70`): mandatory pre-merge regression tests.
- **P1 Full Regression** (`40-69`): full impacted-module test pass.
- **P2 Standard Coverage** (`< 40`): baseline unit checks.

Contributor Milestone Verified.
