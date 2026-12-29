"""Line-level unified diff analyzer for comparing Python source code versions."""

import difflib
from typing import Any


def analyze_code_diff(old_text: str, new_text: str, file_path: str = "module.py") -> dict[str, Any]:
    """Compute unified diff, added/deleted line counts, and structured diff lines for UI rendering."""
    old_lines = old_text.splitlines()
    new_lines = new_text.splitlines()

    diff_lines = list(
        difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile=f"a/{file_path}",
            tofile=f"b/{file_path}",
            lineterm="",
        )
    )

    added_count = 0
    deleted_count = 0
    rendered_lines: list[dict[str, str]] = []

    for line in diff_lines:
        if line.startswith(("+++", "---")):
            rendered_lines.append({"kind": "file-header", "text": line})
        elif line.startswith("@@"):
            rendered_lines.append({"kind": "hunk-header", "text": line})
        elif line.startswith("+"):
            added_count += 1
            rendered_lines.append({"kind": "add", "text": line})
        elif line.startswith("-"):
            deleted_count += 1
            rendered_lines.append({"kind": "del", "text": line})
        else:
            rendered_lines.append({"kind": "ctx", "text": line})

    return {
        "file_path": file_path,
        "added_lines": added_count,
        "deleted_lines": deleted_count,
        "patch_text": "\n".join(diff_lines),
        "rendered_lines": rendered_lines,
        "summary": f"+{added_count} / -{deleted_count} lines",
    }
