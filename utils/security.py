"""Security helpers for safe archive handling, filename sanitization, and path validation."""

import os
import re
from pathlib import Path, PurePosixPath


def sanitize_filename(filename: str, fallback: str = "project.zip") -> str:
    """Strip unsafe path components and characters from a user-supplied filename."""
    if not filename:
        return fallback
    name = os.path.basename(filename.strip().replace("\\", "/"))
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._")
    return cleaned or fallback


def is_safe_archive_member(member_name: str) -> bool:
    """Return True if a ZIP entry name does not escape the extraction root."""
    if not member_name:
        return False
    normalized = member_name.replace("\\", "/")
    if normalized.startswith("/") or normalized.startswith("~"):
        return False
    # Reject Windows drive prefixes like C:/foo
    if len(normalized) >= 2 and normalized[1] == ":" and normalized[0].isalpha():
        return False
    parts = PurePosixPath(normalized).parts
    if any(part == ".." for part in parts):
        return False
    return True


def is_safe_path(base_dir: Path | str, target_path: Path | str) -> bool:
    """Verify that target_path resolves inside base_dir."""
    base = Path(base_dir).resolve()
    target = Path(target_path).resolve()
    try:
        target.relative_to(base)
        return True
    except ValueError:
        return False


def resolve_safe_subpath(base_dir: Path | str, relative_path: str) -> Path:
    """Resolve relative_path inside base_dir or raise ValueError on traversal."""
    if not is_safe_archive_member(relative_path):
        raise ValueError(f"Unsafe relative path detected: {relative_path!r}")
    base = Path(base_dir).resolve()
    candidate = (base / relative_path.replace("\\", "/")).resolve()
    if not is_safe_path(base, candidate):
        raise ValueError(f"Path traversal blocked for: {relative_path!r}")
    return candidate

import hmac
import secrets
from typing import Any
from urllib.parse import urlparse
from flask import Response, session


def generate_csrf_token() -> str:
    """Retrieve or lazily mint a session-scoped CSRF token."""
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_hex(24)
        session["_csrf_token"] = token
    return token


def validate_csrf_token(submitted: str | None) -> bool:
    """Compare submitted CSRF token against session value in constant time."""
    expected = session.get("_csrf_token") or ""
    if not expected or not submitted:
        return False
    return hmac.compare_digest(str(expected), str(submitted))


def apply_security_headers(response: Response) -> Response:
    """Attach hardened defensive HTTP headers across HTML and API responses."""
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
    return response


def is_safe_redirect_url(target: str) -> bool:
    """Validate that a redirect destination remains on local origin."""
    cleaned = (target or "").strip()
    if not cleaned or cleaned.startswith("//") or "\\" in cleaned:
        return False
    parsed = urlparse(cleaned)
    return not parsed.scheme and not parsed.netloc and cleaned.startswith("/")


def sanitize_csv_cell(value: Any) -> str:
    """Neutralize spreadsheet formula-injection prefixes."""
    if value is None:
        return ""
    text = str(value)
    if text and text[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + text
    return text


def audit_runtime_config(config_obj) -> dict[str, Any]:
    """Summarize Flask runtime security flags without exposing secrets."""
    secret = str(config_obj.get("SECRET_KEY", ""))
    weak = len(secret) < 20 or "local-dev-key" in secret or "change-in-prod" in secret
    return {
        "csrf_enabled": bool(config_obj.get("WTF_CSRF_ENABLED", True)),
        "httponly_cookie": bool(config_obj.get("SESSION_COOKIE_HTTPONLY", True)),
        "samesite": str(config_obj.get("SESSION_COOKIE_SAMESITE", "Lax")),
        "testing": bool(config_obj.get("TESTING", False)),
        "max_content_mb": round(int(config_obj.get("MAX_CONTENT_LENGTH", 0)) / (1024 * 1024), 2),
        "weak_secret_warning": weak,
    }
