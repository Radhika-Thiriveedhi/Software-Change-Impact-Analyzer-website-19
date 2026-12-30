"""Security tests verifying safe ZIP archive extraction and upload routes."""

import io
import zipfile
import pytest
from utils.zip_extractor import ZipValidationError, validate_zip_archive


def test_zip_slip_archive_rejected(tmp_path):
    zpath = tmp_path / "evil.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.writestr("../../evil.py", "print('pwn')")
    with pytest.raises(ZipValidationError):
        validate_zip_archive(zpath)


def test_upload_route_rejects_non_zip(app_factory):
    c = app_factory("up1").test_client()
    assert c.get("/upload").status_code == 200
    resp = c.post("/upload", data={"project_name": "BadUpload", "project_zip": (io.BytesIO(b"hello"), "bad.txt")}, content_type="multipart/form-data", follow_redirects=True)
    assert resp.status_code == 200 and c.get("/api/projects").get_json()["count"] == 0


def test_valid_zip_upload_creates_project(app_factory):
    c = app_factory("upok").test_client()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("core.py", "VALUE = 42\n")
        zf.writestr("runner.py", "from core import VALUE\ndef go():\n    return VALUE\n")
    buf.seek(0)
    resp = c.post("/upload", data={"project_name": "ZipApp", "version_label": "v1.0", "project_zip": (buf, "zipapp.zip")}, content_type="multipart/form-data", follow_redirects=True)
    assert resp.status_code == 200 and c.get("/api/projects").get_json()["count"] == 1


def test_sanitize_filename_strips_traversal():
    from utils.security import sanitize_filename

    assert "/" not in sanitize_filename("../../evil app.zip")
