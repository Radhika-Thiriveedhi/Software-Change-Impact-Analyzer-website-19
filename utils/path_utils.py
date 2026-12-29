"""Path and Python module-naming normalization helpers."""

from pathlib import PurePosixPath

from utils.constants import EXCLUDED_DIRS


def normalize_rel_path(path: str) -> str:
    """Normalize any relative path to clean POSIX forward-slash format without leading './'."""
    cleaned = str(path).replace("\\", "/").strip()
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    return cleaned.lstrip("/")


def path_to_module_name(relative_path: str) -> str:
    """Convert a relative .py path (e.g. 'pkg/sub/mod.py' or 'pkg/__init__.py') to dotted module name."""
    norm = normalize_rel_path(relative_path)
    pure = PurePosixPath(norm)
    parts = list(pure.parts)
    if not parts:
        return ""
    filename = parts[-1]
    if filename.endswith(".py"):
        stem = filename[:-3]
    else:
        stem = filename
    if stem == "__init__":
        parts = parts[:-1]
    else:
        parts[-1] = stem
    return ".".join(p for p in parts if p)


def get_package_name(relative_path: str) -> str:
    """Return the enclosing package dotted path for a relative Python file path."""
    norm = normalize_rel_path(relative_path)
    pure = PurePosixPath(norm)
    parts = list(pure.parts)
    if len(parts) <= 1:
        return ""
    if parts[-1] == "__init__.py":
        return ".".join(parts[:-1])
    return ".".join(parts[:-1])


def is_excluded_path(relative_path: str) -> bool:
    """Return True if any segment of relative_path belongs to EXCLUDED_DIRS."""
    norm = normalize_rel_path(relative_path)
    parts = [p for p in PurePosixPath(norm).parts if p not in (".", "")]
    return any(part in EXCLUDED_DIRS or part.endswith(".egg-info") for part in parts)
