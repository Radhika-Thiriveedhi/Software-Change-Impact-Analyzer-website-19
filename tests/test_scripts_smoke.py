"""Automated checks verifying offline quality audit and platform smoke tools."""

from scripts.check_quality import run_quality_audit


def test_quality_audit_passes_cleanly():
    res = run_quality_audit()
    assert res["hygiene_issues"] == 0 and res["code_dupes"] == 0 and res["html_dupes"] == 0
