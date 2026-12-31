"""Automated checks verifying offline quality audit and platform smoke tools."""

from scripts.check_quality import run_quality_audit


def test_quality_audit_passes_cleanly():
    res = run_quality_audit()
    assert res["hygiene_issues"] == 0 and res["code_dupes"] == 0 and res["html_dupes"] == 0


def test_verify_platform_smoke_succeeds():
    from scripts.verify_platform import run_smoke_verification

    out = run_smoke_verification()
    assert out["ok"] is True and out["project_count"] >= 2 and out["file_count"] >= 10


def test_quality_cli_subprocess_zero():
    import subprocess, sys
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    res = subprocess.run([sys.executable, str(root / "scripts" / "check_quality.py")], capture_output=True, text=True)
    assert res.returncode == 0 and "code_dupes=0" in res.stdout


def test_smoke_reports_two_projects_minimum():
    from scripts.verify_platform import run_smoke_verification

    assert run_smoke_verification()["project_count"] >= 2


def test_smoke_checks_analytics_endpoints():
    from scripts.verify_platform import run_smoke_verification

    assert run_smoke_verification().get("analytics_checked") is True
