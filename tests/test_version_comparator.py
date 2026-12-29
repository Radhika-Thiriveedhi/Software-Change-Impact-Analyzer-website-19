"""Tests for version comparison (added/deleted/modified files, AST function/import diff, affected modules)."""

from pathlib import Path

from comparison.version_comparator import compare_project_versions


def test_version_comparator_detects_structural_and_impact_changes(tmp_path: Path):
    old_dir = tmp_path / "v1"
    new_dir = tmp_path / "v2"
    old_dir.mkdir()
    new_dir.mkdir()

    (old_dir / "db.py").write_text("def connect():\n    return 'v1'\n", encoding="utf-8")
    (old_dir / "service.py").write_text("from db import connect\n\ndef run():\n    return connect()\n", encoding="utf-8")
    (old_dir / "legacy.py").write_text("def old_fn():\n    return 1\n", encoding="utf-8")

    (new_dir / "db.py").write_text("def connect(timeout=5):\n    return 'v2'\n", encoding="utf-8")
    (new_dir / "service.py").write_text(
        "from db import connect\nfrom cache import get_cache\n\ndef run():\n    return connect(timeout=5)\n",
        encoding="utf-8",
    )
    (new_dir / "cache.py").write_text("def get_cache():\n    return {}\n", encoding="utf-8")

    comp = compare_project_versions(old_dir, new_dir)

    assert comp["added_files"] == ["cache.py"]
    assert comp["deleted_files"] == ["legacy.py"]
    assert comp["modified_files"] == ["db.py", "service.py"]

    by_file = {c["file_path"]: c for c in comp["changes"]}
    assert by_file["db.py"]["function_diff"]["signature_changed"][0]["qualified_name"] == "connect"
    assert "from cache import get_cache" in by_file["service.py"]["import_diff"]["added"]
    assert "service.py" in comp["direct_affected"]
