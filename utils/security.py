"""Security helpers for safe archive handling, filename sanitization, and path validation."""

import os
import re
from pathlib import Path, PurePosixPath


def sanitize_filename(filename: str, fallback: str = "project.zip") -> str:
    """Strip unsafe path components and characters from a user-supplied filename."""
    if not filename:
        return fallback
    name = os.path.basename(filename.strip().replace("\\", "/"))
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._")
    return cleaned or fallback


def is_safe_archive_member(member_name: str) -> bool:
    """Return True if a ZIP entry name does not escape the extraction root."""
    if not member_name:
        return False
    normalized = member_name.replace("\\", "/")
    if normalized.startswith("/") or normalized.startswith("~"):
        return False
    # Reject Windows drive prefixes like C:/foo
    if len(normalized) >= 2 and normalized[1] == ":" and normalized[0].isalpha():
        return False
    parts = PurePosixPath(normalized).parts
    if any(part == ".." for part in parts):
        return False
    return True


def is_safe_path(base_dir: Path | str, target_path: Path | str) -> bool:
    """Verify that target_path resolves inside base_dir."""
    base = Path(base_dir).resolve()
    target = Path(target_path).resolve()
    try:
        target.relative_to(base)
        return True
    except ValueError:
        return False


def resolve_safe_subpath(base_dir: Path | str, relative_path: str) -> Path:
    """Resolve relative_path inside base_dir or raise ValueError on traversal."""
    if not is_safe_archive_member(relative_path):
        raise ValueError(f"Unsafe relative path detected: {relative_path!r}")
    base = Path(base_dir).resolve()
    candidate = (base / relative_path.replace("\\", "/")).resolve()
    if not is_safe_path(base, candidate):
        raise ValueError(f"Path traversal blocked for: {relative_path!r}")
    return candidate
