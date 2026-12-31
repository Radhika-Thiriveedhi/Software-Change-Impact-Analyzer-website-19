"""Repository hygiene, zero-duplication, and WSGI deployment readiness tests."""

from pathlib import Path
from scripts.check_quality import run_quality_audit


def test_repo_zero_duplication_and_hygiene():
    audit = run_quality_audit()
    assert audit == {"hygiene_issues": 0, "code_dupes": 0, "html_dupes": 0}


def test_wsgi_application_health():
    from wsgi import application

    res = application.test_client().get("/health")
    assert res.status_code == 200 and res.get_json()["status"] == "ok"
    assert Path(__file__).resolve().parent.parent.joinpath("docs", "DEPLOYMENT.md").is_file()
