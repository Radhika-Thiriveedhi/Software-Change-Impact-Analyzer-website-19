"""Extract static line metrics, hashes, and Python module metadata for a source file."""

from pathlib import Path
from typing import Any

from utils.file_handler import compute_text_sha256, read_text_safe
from utils.path_utils import get_package_name, normalize_rel_path, path_to_module_name


def extract_file_metadata(file_path: Path | str, relative_path: str, source_text: str | None = None) -> dict[str, Any]:
    """Compute LOC breakdown, hash, file size, and Python module/package identity."""
    path = Path(file_path)
    text = source_text if source_text is not None else read_text_safe(path)
    norm_rel = normalize_rel_path(relative_path)

    lines = text.splitlines()
    blank_lines = 0
    comment_lines = 0
    code_lines = 0

    for line in lines:
        stripped = line.strip()
        if not stripped:
            blank_lines += 1
        elif stripped.startswith("#"):
            comment_lines += 1
        else:
            code_lines += 1

    file_size = path.stat().st_size if path.exists() else len(text.encode("utf-8"))

    return {
        "file_name": Path(norm_rel).name,
        "relative_path": norm_rel,
        "module_name": path_to_module_name(norm_rel),
        "package_name": get_package_name(norm_rel),
        "line_count": len(lines),
        "code_lines": code_lines,
        "comment_lines": comment_lines,
        "blank_lines": blank_lines,
        "file_size": file_size,
        "sha256_hash": compute_text_sha256(text),
    }
