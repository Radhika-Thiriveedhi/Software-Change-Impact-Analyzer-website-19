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
