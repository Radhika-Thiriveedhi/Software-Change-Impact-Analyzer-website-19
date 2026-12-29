"""Tests for dependency analyzer across sample project files."""

from pathlib import Path

from analyzer.dependency_analyzer import analyze_dependencies
from scanner.project_scanner import scan_project_directory


def test_dependency_analyzer_ecommerce_sample():
    sample_dir = Path(__file__).resolve().parent.parent / "sample_projects" / "ecommerce_app"
    scan = scan_project_directory(sample_dir)
    dep_res = analyze_dependencies(scan["files"])

    pairs = {(d["source_path"], d["target_path"]) for d in dep_res["local_dependencies"]}
    assert ("app.py", "database.py") in pairs
    assert ("app.py", "routes.py") in pairs
    assert ("models.py", "database.py") in pairs
    assert ("services.py", "database.py") in pairs
    assert ("services.py", "models.py") in pairs
    assert ("routes.py", "services.py") in pairs
    assert "sqlite3" in dep_res["stdlib_modules"]
