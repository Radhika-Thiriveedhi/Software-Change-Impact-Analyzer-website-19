"""Identifies file-to-file and external dependencies across a scanned Python project."""

from collections import defaultdict
from typing import Any

from analyzer.module_resolver import ModuleResolver


def analyze_dependencies(scanned_files: list[dict[str, Any]]) -> dict[str, Any]:
    """Resolve all AST imports across project files into dependency edges and summaries."""
    resolver = ModuleResolver(scanned_files)
    all_dependencies: list[dict[str, Any]] = []
    local_edges: list[dict[str, Any]] = []
    external_modules: set[str] = set()
    stdlib_modules: set[str] = set()
    by_source: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for file_info in scanned_files:
        src_path = file_info["relative_path"]
        for imp in file_info.get("imports", []):
            resolved_items = resolver.resolve_import(src_path, imp)
            for item in resolved_items:
                # Ignore self-imports when computing edges if module resolves to itself
                if item["is_local"] and item["target_path"] == src_path:
                    item["is_circular"] = True
                all_dependencies.append(item)
                by_source[src_path].append(item)
                if item["is_local"] and item["is_resolved"]:
                    local_edges.append(item)
                elif item["is_stdlib"]:
                    stdlib_modules.add(item["target_module"].split(".")[0])
                else:
                    if item["target_module"]:
                        external_modules.add(item["target_module"].split(".")[0])

    return {
        "dependencies": all_dependencies,
        "local_dependencies": local_edges,
        "by_source": dict(by_source),
        "stdlib_modules": sorted(stdlib_modules),
        "external_modules": sorted(external_modules),
        "resolver": resolver,
    }
