# Testing & QA Guide

Run automated quality, smoke, and pytest suites cleanly:

```bash
python scripts/check_quality.py
python scripts/verify_platform.py
pytest -q
```

## Isolated Fixtures

Every route/model test uses `app_factory` from `tests/conftest.py` backed by per-test `tmp_path` directories.
