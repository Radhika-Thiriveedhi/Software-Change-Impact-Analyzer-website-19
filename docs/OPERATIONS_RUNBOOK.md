# Operations Runbook

Runtime directories (`instance/`, `uploads/`, `extracted_projects/`, `generated_reports/`) are created automatically on startup via `database.db.init_app`.

## Health Verification

Run `python scripts/verify_platform.py` or monitor `GET /api/health` after deployments.
