"""Project directory scanner combining file discovery, metadata, and AST symbol extraction."""

import ast
from pathlib import Path
from typing import Any

from scanner.class_extractor import extract_classes_from_tree
from scanner.directory_scanner import build_directory_tree, scan_directories
from scanner.file_metadata_extractor import extract_file_metadata
from scanner.function_extractor import compute_node_complexity, extract_functions_from_tree
from scanner.import_extractor import extract_imports_from_tree
from scanner.method_extractor import extract_all_methods_from_tree
from scanner.python_file_scanner import scan_python_files
from utils.file_handler import read_text_safe


def scan_project_directory(root_dir: Path | str) -> dict[str, Any]:
    """Scan an entire Python project root safely using AST without executing code."""
    root = Path(root_dir).resolve()
    directories = scan_directories(root)
    py_entries = scan_python_files(root)

    scanned_files: list[dict[str, Any]] = []
    total_loc = 0
    total_functions = 0
    total_classes = 0

    for entry in py_entries:
        abs_path: Path = entry["absolute_path"]
        rel_path: str = entry["relative_path"]
        source_text = read_text_safe(abs_path)
        metadata = extract_file_metadata(abs_path, rel_path, source_text=source_text)

        syntax_valid = True
        syntax_error = ""
        imports: list[dict[str, Any]] = []
        top_functions: list[dict[str, Any]] = []
        methods: list[dict[str, Any]] = []
        classes: list[dict[str, Any]] = []
        complexity_score = 1

        try:
            tree = ast.parse(source_text, filename=rel_path)
            imports = extract_imports_from_tree(tree)
            top_functions = extract_functions_from_tree(tree)
            classes = extract_classes_from_tree(tree)
            methods = extract_all_methods_from_tree(tree)
            complexity_score = compute_node_complexity(tree)
        except SyntaxError as exc:
            syntax_valid = False
            syntax_error = f"Line {exc.lineno or 1}: {exc.msg}"

        all_functions = top_functions + methods
        total_loc += metadata["line_count"]
        total_functions += len(all_functions)
        total_classes += len(classes)

        scanned_files.append(
            {
                **metadata,
                "syntax_valid": syntax_valid,
                "syntax_error": syntax_error,
                "complexity_score": complexity_score,
                "imports": imports,
                "functions": all_functions,
                "classes": classes,
                "source_text": source_text,
            }
        )

    tree_view = build_directory_tree(root, [item["relative_path"] for item in scanned_files])

    return {
        "root_path": str(root),
        "directories": directories,
        "directory_tree": tree_view,
        "files": scanned_files,
        "stats": {
            "file_count": len(scanned_files),
            "total_loc": total_loc,
            "total_functions": total_functions,
            "total_classes": total_classes,
            "syntax_errors": sum(1 for f in scanned_files if not f["syntax_valid"]),
        },
    }
