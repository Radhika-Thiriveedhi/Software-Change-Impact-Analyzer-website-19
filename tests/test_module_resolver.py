"""Tests for local Python module resolution including packages and relative imports."""

from analyzer.module_resolver import ModuleResolver


def test_module_resolver_handles_packages_and_relative_imports():
    files = [
        {"relative_path": "app.py", "module_name": "app", "package_name": ""},
        {"relative_path": "pkg/__init__.py", "module_name": "pkg", "package_name": "pkg"},
        {"relative_path": "pkg/db.py", "module_name": "pkg.db", "package_name": "pkg"},
        {"relative_path": "pkg/sub/service.py", "module_name": "pkg.sub.service", "package_name": "pkg.sub"},
    ]
    resolver = ModuleResolver(files)

    # `from pkg import db` resolves to pkg/db.py rather than pkg/__init__.py
    r1 = resolver.resolve_import("app.py", {"import_type": "from", "module": "pkg", "imported_names": ["db"], "level": 0})
    assert r1[0]["is_local"] is True
    assert r1[0]["target_path"] == "pkg/db.py"

    # Relative parent import from pkg/sub/service.py -> `from .. import db`
    r2 = resolver.resolve_import(
        "pkg/sub/service.py",
        {"import_type": "relative", "module": "", "imported_names": ["db"], "level": 2},
    )
    assert r2[0]["is_local"] is True
    assert r2[0]["target_path"] == "pkg/db.py"

    # Standard library `sqlite3` is tagged as stdlib, not local
    r3 = resolver.resolve_import("pkg/db.py", {"import_type": "import", "module": "sqlite3", "imported_names": [], "level": 0})
    assert r3[0]["is_local"] is False
    assert r3[0]["is_stdlib"] is True
