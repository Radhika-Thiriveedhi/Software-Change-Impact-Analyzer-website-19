"""Python source file discovery scanner."""

import os
from pathlib import Path
from typing import Any

from utils.constants import EXCLUDED_DIRS, PYTHON_EXTENSIONS
from utils.path_utils import is_excluded_path, normalize_rel_path


def scan_python_files(root_dir: Path | str) -> list[dict[str, Any]]:
    """Discover all non-excluded .py files under root_dir in deterministic sorted order."""
    root = Path(root_dir).resolve()
    if not root.exists() or not root.is_dir():
        return []

    discovered: list[dict[str, Any]] = []
    for current_root, dir_names, file_names in os.walk(root):
        dir_names[:] = sorted(
            d for d in dir_names if d not in EXCLUDED_DIRS and not d.endswith(".egg-info")
        )
        for filename in sorted(file_names):
            if Path(filename).suffix.lower() not in PYTHON_EXTENSIONS:
                continue
            full_path = Path(current_root) / filename
            rel_path = normalize_rel_path(str(full_path.resolve().relative_to(root)))
            if is_excluded_path(rel_path):
                continue
            discovered.append(
                {
                    "file_name": filename,
                    "relative_path": rel_path,
                    "absolute_path": full_path,
                }
            )
    discovered.sort(key=lambda item: item["relative_path"])
    return discovered
