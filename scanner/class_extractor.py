"""AST-based class definition extractor."""

import ast
from typing import Any

from scanner.function_extractor import _unparse_safe
from scanner.method_extractor import extract_methods_from_class


def extract_classes_from_tree(tree: ast.AST) -> list[dict[str, Any]]:
    """Extract all class definitions, base classes, decorators, and methods from an AST."""
    classes: list[dict[str, Any]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            bases = [_unparse_safe(b) for b in node.bases]
            decorators = [_unparse_safe(d) for d in node.decorator_list]
            methods = extract_methods_from_class(node)
            classes.append(
                {
                    "name": node.name,
                    "base_classes": [b for b in bases if b],
                    "decorators": [d for d in decorators if d],
                    "line_start": getattr(node, "lineno", 1),
                    "line_end": getattr(node, "end_lineno", getattr(node, "lineno", 1)),
                    "method_count": len(methods),
                    "methods": methods,
                    "docstring": (ast.get_docstring(node) or "").strip(),
                }
            )
    classes.sort(key=lambda item: item["line_start"])
    return classes


def extract_classes(source_code: str) -> list[dict[str, Any]]:
    """Parse Python source and extract all classes."""
    try:
        tree = ast.parse(source_code)
    except SyntaxError:
        return []
    return extract_classes_from_tree(tree)
