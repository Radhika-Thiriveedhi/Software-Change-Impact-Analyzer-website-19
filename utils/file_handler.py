"""Safe file-reading, hashing, copying, and workspace cleanup utilities."""

import hashlib
import shutil
from pathlib import Path

from utils.constants import EXCLUDED_DIRS
from utils.path_utils import is_excluded_path, normalize_rel_path


def read_text_safe(file_path: Path | str) -> str:
    """Read source text safely with UTF-8 and fallback decoding without executing anything."""
    path = Path(file_path)
    raw = path.read_bytes()
    for encoding in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def compute_sha256(file_path: Path | str) -> str:
    """Compute SHA-256 hex digest of a file."""
    path = Path(file_path)
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def compute_text_sha256(text: str) -> str:
    """Compute SHA-256 hex digest for normalized source text."""
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def copy_project_tree(source_dir: Path | str, dest_dir: Path | str) -> Path:
    """Copy a Python project directory while skipping excluded virtualenvs and caches."""
    src = Path(source_dir).resolve()
    dst = Path(dest_dir).resolve()
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True, exist_ok=True)

    for item in src.rglob("*"):
        rel = normalize_rel_path(str(item.relative_to(src)))
        if not rel or is_excluded_path(rel):
            continue
        if item.is_dir():
            (dst / rel).mkdir(parents=True, exist_ok=True)
        elif item.is_file():
            target = dst / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)
    return dst


def remove_directory_safe(target_dir: Path | str) -> None:
    """Remove an extracted project directory if it exists."""
    target = Path(target_dir)
    if target.exists() and target.is_dir():
        shutil.rmtree(target, ignore_errors=True)
