# ImpactScope REST API Reference

- `GET /api/health` — Portfolio health metrics and runtime security posture.
- `GET /api/projects` — Registered Python projects ordered newest first.
- `GET /api/projects/<id>/overview` — Complete file/function/dependency counts and top coupled modules.
- `GET /api/diagnostics` — Portfolio diagnostic counts and elevated risk summary.

## Graph & Impact APIs

- `GET /api/graph/<id>` & `GET /api/graph/<id>/functions` — Cytoscape graph elements.
- `POST /api/impact/<id>` — Simulate direct/indirect downstream module blast radius.

- `GET /api/analytics/blast-radius` & `GET /api/analytics/regression-priority` — Multi-project analytics rollups.
