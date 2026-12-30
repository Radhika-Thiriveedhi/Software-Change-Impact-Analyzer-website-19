# Blast-Radius Pressure Analytics

Implemented in `analyzer/blast_radius_metrics.py` and exposed at `/api/analytics/blast-radius` and `/api/projects/<id>/blast-radius`.

## Containment Tiers

- `>= 70`: Isolated Quarantine Required
- `>= 45`: Elevated Fan-In Exposure
- `>= 20`: Moderate Coupling
- `< 20`: Localized Safe

Day 1 Verified: Blast-radius analytics & `/api/analytics/blast-radius` operational.
