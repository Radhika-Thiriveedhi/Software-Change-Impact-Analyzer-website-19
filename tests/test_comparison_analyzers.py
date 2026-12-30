"""Unit tests for code, function, and import AST diff analyzers."""

from comparison.function_diff_analyzer import analyze_function_diff
from comparison.import_diff_analyzer import analyze_import_diff


def test_function_diff_detects_sig_and_added():
    old = "def calc(x):\n    return x + 1\n"
    new = "def calc(x, tax=0):\n    return x + tax\n\ndef audit():\n    return True\n"
    res = analyze_function_diff(old, new)
    assert "audit" in res["added"]
    assert len(res["body_modified"]) == 1 or len(res["signature_changed"]) == 1
