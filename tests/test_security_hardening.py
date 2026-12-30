"""Security regression tests for headers, CSRF, zip-slip, CSV escaping, and redirects."""

import pytest
from utils.security import (
    audit_runtime_config,
    is_safe_archive_member,
    is_safe_path,
    is_safe_redirect_url,
    resolve_safe_subpath,
    sanitize_csv_cell,
)


@pytest.mark.parametrize(
    ("target", "expected"),
    [
        ("/dashboard", True),
        ("/projects/1", True),
        ("//evil.example/hijack", False),
        ("https://external.example/redirect", False),
        ("/\\bad", False),
        ("", False),
    ],
)
def test_is_safe_redirect_url(target, expected):
    assert is_safe_redirect_url(target) is expected


@pytest.mark.parametrize(
    ("member", "expected"),
    [
        ("pkg/module.py", True),
        ("../escape.py", False),
        ("/etc/passwd", False),
        ("C:/Windows/system.ini", False),
        ("~/.ssh/id_rsa", False),
    ],
)
def test_archive_member_traversal_checks(member, expected):
    assert is_safe_archive_member(member) is expected


def test_security_headers_and_csrf_enforced(app_factory):
    app = app_factory("sec", csrf_enabled=True)
    client = app.test_client()
    r = client.get("/health")
    assert r.status_code == 200
    assert r.headers.get("Cross-Origin-Opener-Policy") == "same-origin"
    assert r.headers.get("X-Content-Type-Options") == "nosniff"
    assert r.headers.get("X-Frame-Options") == "SAMEORIGIN"
    assert client.post("/load-sample/ecommerce_app").status_code == 403


def test_csv_formula_escaping_and_runtime_audit(app_factory, tmp_path):
    assert sanitize_csv_cell("=CMD()") == "'=CMD()"
    assert sanitize_csv_cell("+1+1") == "'+1+1"
    assert sanitize_csv_cell("normal_module.py") == "normal_module.py"
    assert sanitize_csv_cell(None) == ""
    assert is_safe_path(tmp_path, tmp_path / "ok.py") is True
    assert is_safe_path(tmp_path, tmp_path.parent / "bad.py") is False
    with pytest.raises(ValueError):
        resolve_safe_subpath(tmp_path, "../escape.py")
    app = app_factory("audit", csrf_enabled=True)
    rep = audit_runtime_config(app.config)
    assert rep["csrf_enabled"] is True and rep["weak_secret_warning"] is True


def test_404_error_headers(app_factory):
    r = app_factory("e404").test_client().get("/nonexistent-impact-path")
    assert r.status_code == 404
    assert r.headers.get("X-Content-Type-Options") == "nosniff"
    assert r.headers.get("Cross-Origin-Opener-Policy") == "same-origin"


def test_missing_report_download_redirects(app_factory):
    c = app_factory("rep404").test_client()
    assert c.get("/reports/9999/download", follow_redirects=True).status_code == 200
    assert c.get("/reports/9999/preview", follow_redirects=True).status_code == 200


def test_sanitize_csv_whitespace_prefixes():
    assert sanitize_csv_cell("\tSUM(A1)").startswith("'")
    assert sanitize_csv_cell("\rHYPERLINK()").startswith("'")
    assert sanitize_csv_cell("-42").startswith("'")
    assert sanitize_csv_cell("@cmd").startswith("'")


def test_cookie_httponly_and_samesite_defaults(app_factory):
    cfg = app_factory("ck").config
    assert cfg["SESSION_COOKIE_HTTPONLY"] is True and cfg["SESSION_COOKIE_SAMESITE"] == "Lax"
