"""Single-file version comparator orchestrating code, function, and import diffs."""

from typing import Any

from comparison.code_diff_analyzer import analyze_code_diff
from comparison.function_diff_analyzer import analyze_function_diff
from comparison.import_diff_analyzer import analyze_import_diff


def compare_single_file(
    file_path: str,
    old_text: str,
    new_text: str,
    change_type: str = "modified",
) -> dict[str, Any]:
    """Produce a complete code + AST diff descriptor for one file."""
    code_diff = analyze_code_diff(old_text, new_text, file_path=file_path)
    func_diff = analyze_function_diff(old_text, new_text)
    imp_diff = analyze_import_diff(old_text, new_text)

    summary_parts = [code_diff["summary"]]
    if func_diff["added"]:
        summary_parts.append(f"+{len(func_diff['added'])} fn")
    if func_diff["removed"]:
        summary_parts.append(f"-{len(func_diff['removed'])} fn")
    if func_diff["signature_changed"]:
        summary_parts.append(f"{len(func_diff['signature_changed'])} sig changed")
    if func_diff["body_modified"]:
        summary_parts.append(f"{len(func_diff['body_modified'])} fn modified")
    if imp_diff["added"] or imp_diff["removed"]:
        summary_parts.append(f"imports (+{len(imp_diff['added'])}/-{len(imp_diff['removed'])})")

    return {
        "file_path": file_path,
        "change_type": change_type,
        "added_lines": code_diff["added_lines"],
        "deleted_lines": code_diff["deleted_lines"],
        "diff_patch": code_diff["patch_text"],
        "rendered_lines": code_diff["rendered_lines"],
        "diff_summary": " | ".join(summary_parts),
        "function_diff": func_diff,
        "import_diff": imp_diff,
    }
