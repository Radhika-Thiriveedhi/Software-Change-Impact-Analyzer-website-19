"""AST-based class method extractor."""

import ast
from typing import Any

from scanner.function_extractor import build_function_record


def extract_methods_from_class(class_node: ast.ClassDef) -> list[dict[str, Any]]:
    """Extract all methods defined directly inside a ClassDef AST node."""
    methods: list[dict[str, Any]] = []
    for child in class_node.body:
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
            methods.append(build_function_record(child, class_name=class_node.name))
    return methods


def extract_all_methods_from_tree(tree: ast.AST) -> list[dict[str, Any]]:
    """Extract all class methods across an entire parsed module AST."""
    methods: list[dict[str, Any]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            methods.extend(extract_methods_from_class(node))
    return methods


def extract_methods(source_code: str) -> list[dict[str, Any]]:
    """Parse Python source and extract all class methods."""
    try:
        tree = ast.parse(source_code)
    except SyntaxError:
        return []
    return extract_all_methods_from_tree(tree)
