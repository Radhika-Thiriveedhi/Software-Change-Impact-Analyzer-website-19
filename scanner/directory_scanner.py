"""Directory tree scanner that respects virtual environment and VCS exclusions."""

import os
from pathlib import Path
from typing import Any

from utils.constants import EXCLUDED_DIRS
from utils.path_utils import is_excluded_path, normalize_rel_path


def scan_directories(root_dir: Path | str) -> list[str]:
    """Return sorted relative directory paths inside root_dir, skipping excluded folders."""
    root = Path(root_dir).resolve()
    if not root.exists() or not root.is_dir():
        return []

    directories: list[str] = []
    for current_root, dir_names, _ in os.walk(root):
        dir_names[:] = sorted(
            d for d in dir_names if d not in EXCLUDED_DIRS and not d.endswith(".egg-info")
        )
        rel_root = Path(current_root).resolve().relative_to(root)
        norm = normalize_rel_path(str(rel_root))
        if norm and norm != "." and not is_excluded_path(norm):
            directories.append(norm)
    return sorted(directories)


def build_directory_tree(root_dir: Path | str, python_files: list[str] | None = None) -> dict[str, Any]:
    """Build a nested tree dict representing directories and Python files for UI rendering."""
    root = Path(root_dir).resolve()
    tree: dict[str, Any] = {"name": root.name, "type": "dir", "path": "", "children": {}}

    if python_files is None:
        from scanner.python_file_scanner import scan_python_files

        python_files = [item["relative_path"] for item in scan_python_files(root)]

    for rel_path in sorted(python_files):
        parts = normalize_rel_path(rel_path).split("/")
        cursor = tree
        for idx, part in enumerate(parts):
            is_last = idx == len(parts) - 1
            if is_last:
                cursor["children"][part] = {
                    "name": part,
                    "type": "file",
                    "path": rel_path,
                    "children": {},
                }
            else:
                if part not in cursor["children"]:
                    sub_path = "/".join(parts[: idx + 1])
                    cursor["children"][part] = {
                        "name": part,
                        "type": "dir",
                        "path": sub_path,
                        "children": {},
                    }
                cursor = cursor["children"][part]

    def _finalize(node: dict[str, Any]) -> dict[str, Any]:
        children_list = [_finalize(child) for child in node["children"].values()]
        children_list.sort(key=lambda item: (0 if item["type"] == "dir" else 1, item["name"].lower()))
        return {
            "name": node["name"],
            "type": node["type"],
            "path": node["path"],
            "children": children_list,
        }

    return _finalize(tree)
