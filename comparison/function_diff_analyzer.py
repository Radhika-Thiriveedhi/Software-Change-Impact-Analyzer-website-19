"""AST-based function and method diff analyzer between two Python file versions."""

import ast
from typing import Any

from scanner.function_extractor import extract_functions_from_tree
from scanner.method_extractor import extract_all_methods_from_tree


def _collect_ast_function_bodies(source_text: str) -> dict[str, dict[str, Any]]:
    """Parse source_text and return qualified_name -> metadata + normalized AST dump."""
    try:
        tree = ast.parse(source_text)
    except SyntaxError:
        return {}

    records: dict[str, dict[str, Any]] = {}
    top_fns = extract_functions_from_tree(tree)
    methods = extract_all_methods_from_tree(tree)
    meta_by_qname = {fn["qualified_name"]: fn for fn in (top_fns + methods)}

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            qname = node.name
            meta = meta_by_qname.get(qname, {})
            records[qname] = {
                "qualified_name": qname,
                "parameters": meta.get("parameters", []),
                "complexity": meta.get("complexity", 1),
                "ast_dump": ast.dump(node, include_attributes=False),
            }
        elif isinstance(node, ast.ClassDef):
            for child in node.body:
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    qname = f"{node.name}.{child.name}"
                    meta = meta_by_qname.get(qname, {})
                    records[qname] = {
                        "qualified_name": qname,
                        "parameters": meta.get("parameters", []),
                        "complexity": meta.get("complexity", 1),
                        "ast_dump": ast.dump(child, include_attributes=False),
                    }
    return records


def analyze_function_diff(old_text: str, new_text: str) -> dict[str, Any]:
    """Identify added, removed, signature-changed, and body-modified functions between versions."""
    old_fns = _collect_ast_function_bodies(old_text)
    new_fns = _collect_ast_function_bodies(new_text)

    old_names = set(old_fns.keys())
    new_names = set(new_fns.keys())

    added = sorted(new_names - old_names)
    removed = sorted(old_names - new_names)

    signature_changed: list[dict[str, Any]] = []
    body_modified: list[str] = []

    for qname in sorted(old_names & new_names):
        old_fn = old_fns[qname]
        new_fn = new_fns[qname]
        if old_fn["parameters"] != new_fn["parameters"]:
            signature_changed.append(
                {
                    "qualified_name": qname,
                    "old_params": old_fn["parameters"],
                    "new_params": new_fn["parameters"],
                }
            )
        elif old_fn["ast_dump"] != new_fn["ast_dump"]:
            body_modified.append(qname)

    return {
        "added": added,
        "removed": removed,
        "signature_changed": signature_changed,
        "body_modified": body_modified,
        "modified_names": sorted(
            set(added + removed + body_modified + [s["qualified_name"] for s in signature_changed])
        ),
    }
