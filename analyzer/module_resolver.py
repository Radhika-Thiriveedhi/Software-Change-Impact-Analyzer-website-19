"""Resolves Python absolute, package, and relative imports to local project files."""

from typing import Any

from utils.constants import STDLIB_MODULES
from utils.path_utils import get_package_name, normalize_rel_path, path_to_module_name


class ModuleResolver:
    """Builds a module index for a project and resolves AST import statements to local paths."""

    def __init__(self, scanned_files: list[dict[str, Any]]) -> None:
        self.module_to_path: dict[str, str] = {}
        self.path_to_module: dict[str, str] = {}
        self.package_dirs: set[str] = set()

        for file_info in scanned_files:
            rel_path = normalize_rel_path(file_info["relative_path"])
            mod_name = file_info.get("module_name") or path_to_module_name(rel_path)
            if mod_name:
                self.module_to_path[mod_name] = rel_path
                self.path_to_module[rel_path] = mod_name
                # Also support common `src/` source-root convention cleanly
                if mod_name.startswith("src.") and len(mod_name) > 4:
                    short_mod = mod_name[4:]
                    self.module_to_path.setdefault(short_mod, rel_path)
            pkg = file_info.get("package_name") or get_package_name(rel_path)
            if pkg:
                parts = pkg.split(".")
                for i in range(1, len(parts) + 1):
                    self.package_dirs.add(".".join(parts[:i]))

        self.local_roots: set[str] = {
            mod.split(".")[0] for mod in self.module_to_path.keys() if mod
        } | {pkg.split(".")[0] for pkg in self.package_dirs if pkg}

    def _lookup_module(self, dotted_name: str) -> str | None:
        if not dotted_name:
            return None
        return self.module_to_path.get(dotted_name)

    def _resolve_relative_base(self, source_rel_path: str, level: int, module: str) -> str:
        """Compute dotted base module for relative imports (`from .foo import bar`)."""
        pkg = get_package_name(source_rel_path)
        parts = pkg.split(".") if pkg else []
        # level == 1 stays in current package; level > 1 pops (level - 1) segments
        pops = max(0, level - 1)
        if pops > len(parts):
            return ""
        anchor_parts = parts[: len(parts) - pops] if pops else parts
        if module:
            anchor_parts = anchor_parts + module.split(".")
        return ".".join(p for p in anchor_parts if p)

    def resolve_import(self, source_rel_path: str, import_item: dict[str, Any]) -> list[dict[str, Any]]:
        """Resolve a single AST import entry to one or more dependency descriptors."""
        imp_type = import_item.get("import_type", "import")
        module = (import_item.get("module") or "").strip()
        imported_names = import_item.get("imported_names") or []
        level = int(import_item.get("level") or 0)
        line_number = int(import_item.get("line_number") or 1)
        scope_type = import_item.get("scope_type", "module")

        if level > 0:
            base_module = self._resolve_relative_base(source_rel_path, level, module)
        else:
            base_module = module

        if imp_type == "import":
            target_path = self._lookup_module(base_module)
            if not target_path and "." in base_module:
                # Handle `import pkg.sub` when only `pkg` or `pkg/sub.py` exists
                target_path = self._lookup_module(base_module.rsplit(".", 1)[0])
            top_root = base_module.split(".")[0] if base_module else ""
            is_stdlib = top_root in STDLIB_MODULES and target_path is None
            is_local = target_path is not None or (top_root in self.local_roots and not is_stdlib)
            return [
                {
                    "source_path": normalize_rel_path(source_rel_path),
                    "target_path": target_path or "",
                    "target_module": base_module,
                    "import_type": imp_type,
                    "imported_names": imported_names,
                    "line_number": line_number,
                    "scope_type": scope_type,
                    "is_local": bool(target_path),
                    "is_resolved": bool(target_path),
                    "is_stdlib": bool(is_stdlib),
                    "is_circular": False,
                }
            ]

        # `from ... import ...` (absolute or relative)
        results: list[dict[str, Any]] = []
        matched_submodules: list[tuple[str, str, list[str]]] = []
        symbol_names: list[str] = []

        for name in imported_names:
            if name == "*":
                symbol_names.append("*")
                continue
            candidate_mod = f"{base_module}.{name}" if base_module else name
            sub_path = self._lookup_module(candidate_mod)
            if sub_path:
                matched_submodules.append((sub_path, candidate_mod, [name]))
            else:
                symbol_names.append(name)

        for sub_path, candidate_mod, names in matched_submodules:
            results.append(
                {
                    "source_path": normalize_rel_path(source_rel_path),
                    "target_path": sub_path,
                    "target_module": candidate_mod,
                    "import_type": imp_type,
                    "imported_names": names,
                    "line_number": line_number,
                    "scope_type": scope_type,
                    "is_local": True,
                    "is_resolved": True,
                    "is_stdlib": False,
                    "is_circular": False,
                }
            )

        if symbol_names or not matched_submodules:
            base_path = self._lookup_module(base_module)
            top_root = base_module.split(".")[0] if base_module else ""
            is_stdlib = top_root in STDLIB_MODULES and base_path is None
            results.append(
                {
                    "source_path": normalize_rel_path(source_rel_path),
                    "target_path": base_path or "",
                    "target_module": base_module or "(relative)",
                    "import_type": imp_type,
                    "imported_names": symbol_names or imported_names,
                    "line_number": line_number,
                    "scope_type": scope_type,
                    "is_local": bool(base_path),
                    "is_resolved": bool(base_path),
                    "is_stdlib": bool(is_stdlib),
                    "is_circular": False,
                }
            )

        return results
