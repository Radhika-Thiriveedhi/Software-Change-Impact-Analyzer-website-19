"""Detects newly added Python files in the target (new) project version."""

from typing import Any


def detect_added_files(old_files: list[dict[str, Any]], new_files: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return sorted file records present in new_files but missing from old_files."""
    old_paths = {f["relative_path"] for f in old_files}
    added = [f for f in new_files if f["relative_path"] not in old_paths]
    added.sort(key=lambda f: f["relative_path"])
    return added
