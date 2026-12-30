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


def test_modified_and_code_diff():
    from comparison.code_diff_analyzer import analyze_code_diff
    from comparison.modified_file_detector import detect_modified_files

    mods = detect_modified_files([{"relative_path": "a.py", "sha256_hash": "1"}], [{"relative_path": "a.py", "sha256_hash": "2"}])
    assert len(mods) == 1 and mods[0][0]["relative_path"] == "a.py"
    diff = analyze_code_diff("x = 1\n", "x = 2\n", file_path="a.py")
    assert diff["added_lines"] >= 1 and diff["deleted_lines"] >= 1


def test_func_diff_body_vs_unchanged():
    from comparison.function_diff_analyzer import analyze_function_diff

    old = "def a():\n    return 1\n\ndef b():\n    return 2\n"
    new = "def a():\n    return 9\n\ndef b():\n    return 2\n"
    diff = analyze_function_diff(old, new)
    assert len(diff["body_modified"]) == 1


def test_func_diff_removed_detection():
    from comparison.function_diff_analyzer import analyze_function_diff

    diff = analyze_function_diff("def obsolete():\n    pass\n", "def fresh():\n    pass\n")
    assert "obsolete" in diff["removed"] and "fresh" in diff["added"]


def test_import_diff_from_symbols():
    from comparison.import_diff_analyzer import analyze_import_diff

    res = analyze_import_diff("from os import path\n", "from os import path, walk\n")
    assert isinstance(res["added"], list) and len(res["added"]) == 1


def test_import_diff_empty_inputs():
    from comparison.import_diff_analyzer import analyze_import_diff

    res = analyze_import_diff("", "")
    assert res["added"] == [] and res["removed"] == []


def test_file_comparator_combined():
    from comparison.file_comparator import compare_single_file

    res = compare_single_file("a.py", "def f():\n    return 1\n", "import json\ndef f():\n    return 2\n")
    assert res["added_lines"] >= 2 and res["import_diff"]["has_import_changes"] is True


def test_file_comparator_identical():
    from comparison.file_comparator import compare_single_file

    same = "def f():\n    return 1\n"
    res = compare_single_file("m.py", same, same)
    assert res["added_lines"] == 0 and res["deleted_lines"] == 0
