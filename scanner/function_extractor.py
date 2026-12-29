"""AST-based function, parameter, call-target, and complexity extractor."""

import ast
from typing import Any


def _unparse_safe(node: ast.AST | None) -> str:
    if node is None:
        return ""
    try:
        return ast.unparse(node)
    except Exception:
        return ""


def extract_parameters(args: ast.arguments) -> list[str]:
    """Extract ordered readable parameter names from an AST arguments node."""
    params: list[str] = []
    for posonly in getattr(args, "posonlyargs", []):
        params.append(posonly.arg)
    for arg in args.args:
        params.append(arg.arg)
    if args.vararg:
        params.append(f"*{args.vararg.arg}")
    for kw in args.kwonlyargs:
        params.append(kw.arg)
    if args.kwarg:
        params.append(f"**{args.kwarg.arg}")
    return params


def extract_call_targets(node: ast.AST) -> list[str]:
    """Extract unique call expressions (e.g. 'foo', 'db.query', 'self.save') inside a function body."""
    calls: list[str] = []
    seen: set[str] = set()
    for child in ast.walk(node):
        if isinstance(child, ast.Call):
            target = _unparse_safe(child.func)
            if target and target not in seen:
                seen.add(target)
                calls.append(target)
    return calls


def compute_node_complexity(node: ast.AST) -> int:
    """Calculate McCabe-style cyclomatic complexity for an AST function or module subtree."""
    complexity = 1
    for child in ast.walk(node):
        if isinstance(
            child,
            (
                ast.If,
                ast.For,
                ast.AsyncFor,
                ast.While,
                ast.ExceptHandler,
                ast.With,
                ast.AsyncWith,
                ast.IfExp,
                ast.Assert,
                ast.comprehension,
            ),
        ):
            complexity += 1
        elif isinstance(child, ast.BoolOp):
            complexity += max(0, len(child.values) - 1)
    return complexity


def build_function_record(
    node: ast.FunctionDef | ast.AsyncFunctionDef,
    class_name: str = "",
) -> dict[str, Any]:
    """Build a structured metadata dict from an AST FunctionDef or AsyncFunctionDef."""
    is_method = bool(class_name)
    qualified_name = f"{class_name}.{node.name}" if is_method else node.name
    decorators = [_unparse_safe(dec) for dec in node.decorator_list]
    docstring = ast.get_docstring(node) or ""
    return {
        "name": node.name,
        "class_name": class_name,
        "qualified_name": qualified_name,
        "line_start": getattr(node, "lineno", 1),
        "line_end": getattr(node, "end_lineno", getattr(node, "lineno", 1)),
        "parameters": extract_parameters(node.args),
        "calls": extract_call_targets(node),
        "decorators": [d for d in decorators if d],
        "complexity": compute_node_complexity(node),
        "is_method": is_method,
        "is_async": isinstance(node, ast.AsyncFunctionDef),
        "docstring": docstring.strip(),
    }


def extract_functions_from_tree(tree: ast.AST) -> list[dict[str, Any]]:
    """Extract top-level functions (excluding class methods, handled by method_extractor)."""
    functions: list[dict[str, Any]] = []
    if not isinstance(tree, ast.Module):
        return functions
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions.append(build_function_record(node, class_name=""))
    return functions


def extract_functions(source_code: str) -> list[dict[str, Any]]:
    """Parse Python source and extract top-level functions."""
    try:
        tree = ast.parse(source_code)
    except SyntaxError:
        return []
    return extract_functions_from_tree(tree)
