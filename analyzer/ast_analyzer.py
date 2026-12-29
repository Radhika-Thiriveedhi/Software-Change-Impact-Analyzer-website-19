"""Single-file AST analyzer providing symbol definitions, imports, and complexity."""

import ast
from pathlib import Path
from typing import Any

from scanner.class_extractor import extract_classes_from_tree
from scanner.function_extractor import compute_node_complexity, extract_functions_from_tree
from scanner.import_extractor import extract_imports_from_tree
from scanner.method_extractor import extract_all_methods_from_tree
from utils.file_handler import read_text_safe


def analyze_source(source_code: str, filename: str = "<module>") -> dict[str, Any]:
    """Analyze Python source code purely via AST without executing anything."""
    try:
        tree = ast.parse(source_code, filename=filename)
    except SyntaxError as exc:
        return {
            "syntax_valid": False,
            "syntax_error": f"Line {exc.lineno or 1}: {exc.msg}",
            "imports": [],
            "functions": [],
            "classes": [],
            "defined_symbols": [],
            "complexity_score": 1,
        }

    imports = extract_imports_from_tree(tree)
    top_functions = extract_functions_from_tree(tree)
    classes = extract_classes_from_tree(tree)
    methods = extract_all_methods_from_tree(tree)
    all_functions = top_functions + methods

    defined_symbols = [fn["name"] for fn in top_functions] + [cls["name"] for cls in classes]
    return {
        "syntax_valid": True,
        "syntax_error": "",
        "imports": imports,
        "functions": all_functions,
        "classes": classes,
        "defined_symbols": sorted(set(defined_symbols)),
        "complexity_score": compute_node_complexity(tree),
    }


def analyze_file(file_path: Path | str) -> dict[str, Any]:
    """Read and analyze a Python file from disk using AST."""
    path = Path(file_path)
    source = read_text_safe(path)
    return analyze_source(source, filename=path.name)
