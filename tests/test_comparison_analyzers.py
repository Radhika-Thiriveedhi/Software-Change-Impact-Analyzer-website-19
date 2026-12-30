"""Unit tests for code, function, and import AST diff analyzers."""

from comparison.function_diff_analyzer import analyze_function_diff
from comparison.import_diff_analyzer import analyze_import_diff


def test_function_diff_detects_sig_and_added():
    old = "def calc(x):\n    return x + 1\n"
    new = "def calc(x, tax=0):\n    return x + tax\n\ndef audit():\n    return True\n"
    res = analyze_function_diff(old, new)
    assert "audit" in res["added"]
    assert len(res["body_modified"]) == 1 or len(res["signature_changed"]) == 1


def test_import_diff_detection():
    res = analyze_import_diff("import os\nimport json\n", "import os\nimport pathlib\n")
    assert len(res["added"]) >= 1 and len(res["removed"]) >= 1


def test_added_deleted_file_detectors():
    from comparison.added_file_detector import detect_added_files
    from comparison.deleted_file_detector import detect_deleted_files

    old_list = [{"relative_path": "a.py", "sha256_hash": "1"}, {"relative_path": "b.py", "sha256_hash": "2"}]
    new_list = [{"relative_path": "a.py", "sha256_hash": "1"}, {"relative_path": "c.py", "sha256_hash": "3"}]
    assert [r["relative_path"] for r in detect_added_files(old_list, new_list)] == ["c.py"]
    assert [r["relative_path"] for r in detect_deleted_files(old_list, new_list)] == ["b.py"]
