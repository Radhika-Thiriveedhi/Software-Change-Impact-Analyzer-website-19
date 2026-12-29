"""Tests for added, deleted, and modified file detection plus Zip-Slip safety."""

import zipfile
from pathlib import Path

import pytest

from analyzer.change_detector import detect_file_changes
from utils.zip_extractor import ZipValidationError, extract_zip_safely


def test_change_detector_identifies_added_deleted_modified():
    old_files = [
        {"relative_path": "a.py", "sha256_hash": "111"},
        {"relative_path": "b.py", "sha256_hash": "222"},
        {"relative_path": "c.py", "sha256_hash": "333"},
    ]
    new_files = [
        {"relative_path": "a.py", "sha256_hash": "111"},
        {"relative_path": "b.py", "sha256_hash": "999"},
        {"relative_path": "d.py", "sha256_hash": "444"},
    ]
    res = detect_file_changes(old_files, new_files)

    assert res["added_files"] == ["d.py"]
    assert res["deleted_files"] == ["c.py"]
    assert res["modified_files"] == ["b.py"]
    assert res["unchanged_files"] == ["a.py"]
    assert res["total_changes"] == 3


def test_zip_extractor_blocks_path_traversal(tmp_path: Path):
    bad_zip = tmp_path / "evil.zip"
    with zipfile.ZipFile(bad_zip, "w") as zf:
        zf.writestr("../../outside.py", "print('escape')\n")

    with pytest.raises(ZipValidationError):
        extract_zip_safely(bad_zip, tmp_path / "dest")
