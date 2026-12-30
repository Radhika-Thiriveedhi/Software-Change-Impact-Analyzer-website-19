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
