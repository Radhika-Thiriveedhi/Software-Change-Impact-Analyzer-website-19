"""Safe ZIP extraction with Zip-Slip prevention, size caps, and root folder unwrapping."""

import zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from utils.path_utils import is_excluded_path, normalize_rel_path
from utils.security import is_safe_archive_member, resolve_safe_subpath


class ZipValidationError(ValueError):
    """Raised when an uploaded ZIP fails security or integrity validation."""


@dataclass
class ExtractionSummary:
    destination: Path
    extracted_files: int
    skipped_files: int
    total_bytes: int
    unwrapped_root: str = ""


def _detect_single_root(member_names: list[str]) -> str:
    """If every non-excluded file lives inside one top-level folder, return that prefix."""
    top_levels: set[str] = set()
    for raw_name in member_names:
        norm = normalize_rel_path(raw_name)
        if not norm or norm.endswith("/"):
            continue
        parts = PurePosixPath(norm).parts
        if len(parts) <= 1:
            return ""
        if parts[0] in ("__MACOSX",):
            continue
        top_levels.add(parts[0])
        if len(top_levels) > 1:
            return ""
    if len(top_levels) == 1:
        root = next(iter(top_levels))
        return root
    return ""


def validate_zip_archive(
    zip_path: Path | str,
    max_files: int = 5000,
    max_uncompressed_bytes: int = 120 * 1024 * 1024,
) -> list[zipfile.ZipInfo]:
    """Validate a ZIP file's integrity, paths, file count, and uncompressed size."""
    archive = Path(zip_path)
    if not archive.exists() or not archive.is_file():
        raise ZipValidationError("Uploaded archive does not exist.")
    if not zipfile.is_zipfile(archive):
        raise ZipValidationError("Uploaded file is not a valid ZIP archive.")

    try:
        with zipfile.ZipFile(archive, "r") as zf:
            infos = zf.infolist()
            if not infos:
                raise ZipValidationError("Uploaded ZIP archive is empty.")
            if len(infos) > max_files:
                raise ZipValidationError(f"ZIP contains {len(infos)} entries, exceeding the limit of {max_files}.")

            total_size = 0
            for info in infos:
                if not is_safe_archive_member(info.filename):
                    raise ZipValidationError(f"Unsafe path entry blocked in ZIP: {info.filename}")
                total_size += max(0, info.file_size)
                if total_size > max_uncompressed_bytes:
                    raise ZipValidationError("Uncompressed ZIP content exceeds maximum allowed extraction limit.")
            return infos
    except zipfile.BadZipFile as exc:
        raise ZipValidationError("ZIP archive appears corrupted or unreadable.") from exc


def extract_zip_safely(
    zip_path: Path | str,
    destination: Path | str,
    max_files: int = 5000,
    max_uncompressed_bytes: int = 120 * 1024 * 1024,
) -> ExtractionSummary:
    """Safely extract a validated ZIP archive into destination while excluding noisy directories."""
    infos = validate_zip_archive(zip_path, max_files=max_files, max_uncompressed_bytes=max_uncompressed_bytes)
    dest_dir = Path(destination).resolve()
    dest_dir.mkdir(parents=True, exist_ok=True)

    file_names = [info.filename for info in infos if not info.is_dir()]
    single_root = _detect_single_root(file_names)

    extracted_count = 0
    skipped_count = 0
    total_bytes = 0

    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in infos:
            if info.is_dir():
                continue

            norm_name = normalize_rel_path(info.filename)
            if not norm_name or norm_name.startswith("__MACOSX/"):
                skipped_count += 1
                continue

            if single_root and norm_name.startswith(single_root + "/"):
                rel_name = norm_name[len(single_root) + 1 :]
            else:
                rel_name = norm_name

            if not rel_name or is_excluded_path(rel_name):
                skipped_count += 1
                continue

            # Skip symlinks inside ZIP (Unix external_attr S_IFLNK = 0o120000)
            if (info.external_attr >> 16) & 0o170000 == 0o120000:
                skipped_count += 1
                continue

            target_path = resolve_safe_subpath(dest_dir, rel_name)
            target_path.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info, "r") as src, target_path.open("wb") as dst:
                while True:
                    chunk = src.read(65536)
                    if not chunk:
                        break
                    total_bytes += len(chunk)
                    if total_bytes > max_uncompressed_bytes:
                        raise ZipValidationError("Extraction aborted: uncompressed size limit exceeded.")
                    dst.write(chunk)
            extracted_count += 1

    return ExtractionSummary(
        destination=dest_dir,
        extracted_files=extracted_count,
        skipped_files=skipped_count,
        total_bytes=total_bytes,
        unwrapped_root=single_root,
    )


def create_zip_from_directory(source_dir: Path | str, output_zip: Path | str) -> Path:
    """Create a clean ZIP archive from a directory (useful for tests and exporting samples)."""
    src = Path(source_dir).resolve()
    out = Path(output_zip).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in sorted(src.rglob("*")):
            if not file_path.is_file():
                continue
            rel = normalize_rel_path(str(file_path.relative_to(src)))
            if is_excluded_path(rel):
                continue
            zf.write(file_path, arcname=rel)
    return out
