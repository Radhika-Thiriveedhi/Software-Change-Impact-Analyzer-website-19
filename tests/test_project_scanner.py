"""Tests for directory & Python project scanning and exclusion rules."""

from pathlib import Path

from scanner.project_scanner import scan_project_directory


def test_project_scanner_excludes_venv_and_pycache(tmp_path: Path):
    (tmp_path / "app.py").write_text("import utils\n", encoding="utf-8")
    (tmp_path / "utils.py").write_text("def ping():\n    return 'ok'\n", encoding="utf-8")
    (tmp_path / "venv" / "lib").mkdir(parents=True)
    (tmp_path / "venv" / "lib" / "ignored.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "__pycache__").mkdir()
    (tmp_path / "__pycache__" / "app.cpython-311.pyc").write_bytes(b"00")
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "hook.py").write_text("y = 2\n", encoding="utf-8")

    result = scan_project_directory(tmp_path)
    rel_paths = [f["relative_path"] for f in result["files"]]

    assert rel_paths == ["app.py", "utils.py"]
    assert result["stats"]["file_count"] == 2
    assert result["stats"]["total_functions"] == 1


def test_project_scanner_handles_syntax_errors_gracefully(tmp_path: Path):
    (tmp_path / "broken.py").write_text("def bad(:\n    pass\n", encoding="utf-8")
    (tmp_path / "healthy.py").write_text("def good():\n    return 42\n", encoding="utf-8")

    result = scan_project_directory(tmp_path)
    by_path = {f["relative_path"]: f for f in result["files"]}

    assert by_path["broken.py"]["syntax_valid"] is False
    assert "Line 1" in by_path["broken.py"]["syntax_error"]
    assert by_path["healthy.py"]["syntax_valid"] is True
    assert result["stats"]["syntax_errors"] == 1
