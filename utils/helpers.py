"""General formatting, JSON, and slug helpers for ImpactScope."""

import json
import re
from datetime import datetime, timezone
from typing import Any


def slugify(text: str, fallback: str = "project") -> str:
    """Create a clean URL-safe lowercase slug."""
    cleaned = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return cleaned or fallback


def utc_now_str() -> str:
    """Return ISO-formatted UTC timestamp readable in UI and SQLite."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def safe_json_dumps(data: Any) -> str:
    """Serialize Python structures cleanly to JSON string."""
    return json.dumps(data, ensure_ascii=False, default=str)


def safe_json_loads(raw: str | None, default: Any = None) -> Any:
    """Safely deserialize JSON text, returning default on parse error or None."""
    if default is None:
        default = {}
    if not raw:
        return default
    if not isinstance(raw, str):
        return raw
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return default


def format_bytes(num_bytes: int | float) -> str:
    """Format byte counts into human-readable units."""
    size = float(max(0, num_bytes or 0))
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024.0 or unit == "GB":
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024.0
    return f"{int(size)} B"


def risk_badge_class(level: str) -> str:
    """Return warm semantic CSS modifier class for risk levels (strictly zero blue)."""
    mapping = {
        "Critical": "badge-critical",
        "High": "badge-high",
        "Medium": "badge-medium",
        "Low": "badge-low",
    }
    return mapping.get(level, "badge-neutral")
