"""Detects deleted Python files removed between the baseline (old) and target (new) versions."""

from typing import Any


def detect_deleted_files(old_files: list[dict[str, Any]], new_files: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return sorted file records present in old_files but missing from new_files."""
    new_paths = {f["relative_path"] for f in new_files}
    deleted = [f for f in old_files if f["relative_path"] not in new_paths]
    deleted.sort(key=lambda f: f["relative_path"])
    return deleted
