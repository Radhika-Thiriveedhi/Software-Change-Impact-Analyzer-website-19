"""Integrity verification for exported PDF, CSV, and JSON impact reports."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def verify_export_artifact(file_path: str | Path) -> dict[str, Any]:
    """Check whether exported PDF/CSV/JSON report exists and matches expected structure."""
    p = Path(file_path)
    if not p.is_file():
        return {"exists": False, "valid": False, "format": p.suffix.lstrip(".").lower(), "size_bytes": 0}
    raw = p.read_bytes()
    ext = p.suffix.lstrip(".").lower()
    valid = False
    if ext == "pdf":
        valid = raw.startswith(b"%PDF-") and len(raw) > 250
    elif ext == "json":
        obj = json.loads(raw.decode("utf-8"))
        valid = isinstance(obj, dict) and ("project" in obj or "elements" in obj or "ok" in obj)
    elif ext == "csv":
        lines = [ln for ln in raw.decode("utf-8", errors="ignore").splitlines() if ln.strip()]
        valid = len(lines) >= 1 and "," in lines[0]
    return {"exists": True, "valid": valid, "format": ext, "size_bytes": len(raw)}
