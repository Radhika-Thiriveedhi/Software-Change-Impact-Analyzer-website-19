"""AST import diff analyzer comparing import statements between old and new file versions."""

from typing import Any

from scanner.import_extractor import extract_imports


def _import_signature(imp: dict[str, Any]) -> str:
    return imp.get("statement") or f"{imp.get('import_type')}:{imp.get('module')}:{','.join(imp.get('imported_names', []))}"


def analyze_import_diff(old_text: str, new_text: str) -> dict[str, Any]:
    """Compare AST-extracted import statements between old and new source code."""
    old_imports = extract_imports(old_text)
    new_imports = extract_imports(new_text)

    old_sigs = {_import_signature(i) for i in old_imports}
    new_sigs = {_import_signature(i) for i in new_imports}

    added = sorted(new_sigs - old_sigs)
    removed = sorted(old_sigs - new_sigs)

    return {
        "added": added,
        "removed": removed,
        "has_import_changes": bool(added or removed),
    }
