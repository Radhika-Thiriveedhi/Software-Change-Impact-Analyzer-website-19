"""Detects modified Python files whose source content changed between versions."""

from typing import Any

from utils.file_handler import compute_text_sha256


def detect_modified_files(old_files: list[dict[str, Any]], new_files: list[dict[str, Any]]) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    """Return sorted pairs of (old_file, new_file) for files present in both versions with different hashes."""
    old_map = {f["relative_path"]: f for f in old_files}
    new_map = {f["relative_path"]: f for f in new_files}

    modified_pairs: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for path in sorted(set(old_map) & set(new_map)):
        old_item = old_map[path]
        new_item = new_map[path]
        old_hash = old_item.get("sha256_hash") or compute_text_sha256(old_item.get("source_text", ""))
        new_hash = new_item.get("sha256_hash") or compute_text_sha256(new_item.get("source_text", ""))
        if old_hash != new_hash:
            modified_pairs.append((old_item, new_item))
    return modified_pairs
