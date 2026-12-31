# ImpactScope v1.0.0 Release Notes

- Zero Python or HTML duplication (`templates/_macros.html`, `analyzer/_graph_utils.py`, consolidated SQL models).
- Zero `.innerHTML` usage across interactive Cytoscape & SVG visualizations.
- Complete REST `/api/*` endpoints, blast-radius & regression-priority analytics, CI automation, and full pytest coverage.

## Analytics Milestones

- Contrib 1: `analyzer/blast_radius_metrics.py`
- Contrib 3: `analyzer/regression_priority.py`

Final Check Passed: `check_quality.py`, `verify_platform.py`, and `pytest -q`.
