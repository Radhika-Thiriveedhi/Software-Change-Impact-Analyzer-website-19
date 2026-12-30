"""Shared internal iteration utilities for dependency and call graph builders."""

from __future__ import annotations

from typing import Any, Iterator


def iter_resolved_local_deps(dependencies: list[dict[str, Any]]) -> Iterator[tuple[str, str, dict[str, Any]]]:
    """Yield (source_path, target_path, dep_record) for resolved local module imports."""
    for dep in dependencies:
        if not dep.get("is_local") or not dep.get("is_resolved"):
            continue
        src = dep.get("source_path") or ""
        tgt = dep.get("target_path") or ""
        if src and tgt:
            yield src, tgt, dep
