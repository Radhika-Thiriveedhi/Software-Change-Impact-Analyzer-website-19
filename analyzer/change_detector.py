"""Change detector identifying added, deleted, and modified files between snapshots."""

from typing import Any


def detect_file_changes(
    old_files: list[dict[str, Any]],
    new_files: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compare two sets of file metadata dicts using relative_path and sha256_hash."""
    old_map = {f["relative_path"]: f for f in old_files}
    new_map = {f["relative_path"]: f for f in new_files}

    old_paths = set(old_map.keys())
    new_paths = set(new_map.keys())

    added = sorted(new_paths - old_paths)
    deleted = sorted(old_paths - new_paths)
    common = sorted(old_paths & new_paths)

    modified: list[str] = []
    unchanged: list[str] = []
    for rel_path in common:
        if old_map[rel_path].get("sha256_hash") != new_map[rel_path].get("sha256_hash"):
            modified.append(rel_path)
        else:
            unchanged.append(rel_path)

    return {
        "added_files": added,
        "deleted_files": deleted,
        "modified_files": modified,
        "unchanged_files": unchanged,
        "changed_files": sorted(set(added + deleted + modified)),
        "total_changes": len(added) + len(deleted) + len(modified),
    }
