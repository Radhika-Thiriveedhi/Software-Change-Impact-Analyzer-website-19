"""Input validators for projects, uploads, comparisons, and impact queries."""

from pathlib import Path

from utils.constants import SUPPORTED_GRAPH_FILTERS


def validate_project_name(name: str) -> tuple[bool, str]:
    """Validate a project name."""
    cleaned = (name or "").strip()
    if len(cleaned) < 2:
        return False, "Project name must be at least 2 characters long."
    if len(cleaned) > 100:
        return False, "Project name must be 100 characters or fewer."
    return True, cleaned


def validate_zip_filename(filename: str) -> tuple[bool, str]:
    """Ensure uploaded filename has a .zip extension."""
    if not filename or not filename.strip():
        return False, "Please select a Python project ZIP archive to upload."
    if Path(filename.strip()).suffix.lower() != ".zip":
        return False, "Only .zip project archives are supported."
    return True, ""


def validate_graph_filter(filter_name: str) -> str:
    """Return a validated graph filter mode or default to 'all'."""
    cleaned = (filter_name or "all").strip().lower()
    if cleaned in SUPPORTED_GRAPH_FILTERS:
        return cleaned
    return "all"


def validate_comparison_pair(base_id: int | None, target_id: int | None) -> tuple[bool, str]:
    """Ensure two distinct project IDs are provided for comparison."""
    if not base_id or not target_id:
        return False, "Please select both a baseline (old) version and a target (new) version."
    if int(base_id) == int(target_id):
        return False, "Baseline and target versions must be two distinct project snapshots."
    return True, ""
