"""AST-based Python import statement extractor (zero code execution)."""

import ast
from typing import Any


class _ImportVisitor(ast.NodeVisitor):
    """Collects top-level, conditional, and function-scoped Python imports."""

    def __init__(self) -> None:
        self.imports: list[dict[str, Any]] = []
        self._scope_stack: list[str] = ["module"]

    def _current_scope(self) -> str:
        return self._scope_stack[-1] if self._scope_stack else "module"

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._scope_stack.append("function")
        self.generic_visit(node)
        self._scope_stack.pop()

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._scope_stack.append("function")
        self.generic_visit(node)
        self._scope_stack.pop()

    def visit_Try(self, node: ast.Try) -> None:
        self._scope_stack.append("conditional")
        for stmt in node.body:
            self.visit(stmt)
        for handler in node.handlers:
            self.visit(handler)
        for stmt in node.orelse:
            self.visit(stmt)
        for stmt in node.finalbody:
            self.visit(stmt)
        self._scope_stack.pop()

    def visit_If(self, node: ast.If) -> None:
        # Detect `if TYPE_CHECKING:` blocks vs regular conditional imports
        is_type_checking = isinstance(node.test, ast.Name) and node.test.id == "TYPE_CHECKING"
        if is_type_checking:
            self._scope_stack.append("type_checking")
        self.generic_visit(node)
        if is_type_checking:
            self._scope_stack.pop()

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            self.imports.append(
                {
                    "import_type": "import",
                    "module": alias.name,
                    "imported_names": [],
                    "aliases": {alias.name: alias.asname} if alias.asname else {},
                    "level": 0,
                    "line_number": getattr(node, "lineno", 1),
                    "scope_type": self._current_scope(),
                    "statement": f"import {alias.name}" + (f" as {alias.asname}" if alias.asname else ""),
                }
            )

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        level = node.level or 0
        module = node.module or ""
        names = [alias.name for alias in node.names]
        aliases = {alias.name: alias.asname for alias in node.names if alias.asname}
        dots = "." * level
        import_type = "relative" if level > 0 else "from"
        rendered_names = ", ".join(
            f"{a.name} as {a.asname}" if a.asname else a.name for a in node.names
        )
        self.imports.append(
            {
                "import_type": import_type,
                "module": module,
                "imported_names": names,
                "aliases": aliases,
                "level": level,
                "line_number": getattr(node, "lineno", 1),
                "scope_type": self._current_scope(),
                "statement": f"from {dots}{module} import {rendered_names}",
            }
        )


def extract_imports_from_tree(tree: ast.AST) -> list[dict[str, Any]]:
    """Extract normalized import entries from an already-parsed AST tree."""
    visitor = _ImportVisitor()
    visitor.visit(tree)
    return visitor.imports


def extract_imports(source_code: str) -> list[dict[str, Any]]:
    """Parse Python source safely with AST and extract all import statements."""
    try:
        tree = ast.parse(source_code)
    except SyntaxError:
        return []
    return extract_imports_from_tree(tree)
