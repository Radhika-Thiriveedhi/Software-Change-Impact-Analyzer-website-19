"""Dependency, file, function, and circular import analysis routes."""

from flask import Blueprint, render_template, request

from routes import resolve_project_context
from services.analysis_service import AnalysisService
from services.file_service import FileService

dependency_bp = Blueprint("dependency", __name__)


@dependency_bp.route("/analysis")
def analysis_overview():
    """High-level analysis summary for the active project."""
    projects, active = resolve_project_context()
    overview = AnalysisService.get_project_overview(active["id"]) if active else None
    return render_template(
        "analysis/analysis_overview.html",
        projects=projects,
        active_project=active,
        overview=overview,
    )


@dependency_bp.route("/analysis/dependencies")
def dependency_analysis():
    """Detailed table of local, stdlib, and third-party module dependencies."""
    projects, active = resolve_project_context()
    overview = AnalysisService.get_project_overview(active["id"]) if active else None
    scope_filter = request.args.get("scope", "all")
    return render_template(
        "analysis/dependency_analysis.html",
        projects=projects,
        active_project=active,
        overview=overview,
        scope_filter=scope_filter,
    )


@dependency_bp.route("/analysis/file")
def file_analysis():
    """Inspect a single Python source file's AST metadata, code preview, and dependents."""
    projects, active = resolve_project_context()
    files = FileService.list_project_files(active["id"]) if active else []
    requested_file = request.args.get("file", "")
    if not requested_file and files:
        requested_file = files[0]["relative_path"]

    inspection = (
        FileService.get_file_inspection(active["id"], requested_file)
        if active and requested_file
        else None
    )
    return render_template(
        "analysis/file_analysis.html",
        projects=projects,
        active_project=active,
        files=files,
        selected_file=requested_file,
        inspection=inspection,
    )


@dependency_bp.route("/analysis/functions")
def function_analysis():
    """Inspect extracted functions and methods across the active project."""
    projects, active = resolve_project_context()
    overview = AnalysisService.get_project_overview(active["id"]) if active else None
    return render_template(
        "analysis/function_analysis.html",
        projects=projects,
        active_project=active,
        overview=overview,
    )


@dependency_bp.route("/analysis/circular")
def circular_dependencies():
    """Display detected circular import chains and cycle-breaking guidance."""
    projects, active = resolve_project_context()
    overview = AnalysisService.get_project_overview(active["id"]) if active else None
    return render_template(
        "analysis/circular_dependencies.html",
        projects=projects,
        active_project=active,
        overview=overview,
    )
