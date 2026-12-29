"""Project management and file explorer routes."""

from pathlib import Path

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for

from models.file_model import FileModel
from services.analysis_service import AnalysisService
from services.file_service import FileService
from services.project_service import ProjectService
from utils.validators import validate_project_name

project_bp = Blueprint("project", __name__)


@project_bp.route("/projects")
def list_projects():
    """List all registered Python projects."""
    projects = ProjectService.list_projects()
    return render_template("projects/projects.html", projects=projects)


@project_bp.route("/projects/create", methods=["GET", "POST"])
def create_project():
    """Create a project from a local folder path or built-in sample."""
    if request.method == "POST":
        mode = request.form.get("mode", "local_path")
        if mode == "sample":
            sample_key = request.form.get("sample_key", "ecommerce_app")
            version_label = request.form.get("version_label", "v1.0").strip() or "v1.0"
            try:
                project_id, _ = ProjectService.create_from_sample(sample_key, version_label=version_label)
                AnalysisService.run_project_analysis(project_id)
                flash("Sample project created and scanned.", "success")
                return redirect(url_for("project.project_details", project_id=project_id))
            except Exception as exc:
                flash(f"Could not initialize sample project: {exc}", "danger")
                return render_template("projects/create_project.html")

        name = request.form.get("name", "")
        ok_name, cleaned_name = validate_project_name(name)
        if not ok_name:
            flash(cleaned_name, "danger")
            return render_template("projects/create_project.html")

        local_path = (request.form.get("local_path") or "").strip()
        description = (request.form.get("description") or "").strip()
        version_label = (request.form.get("version_label") or "v1.0").strip()

        target = Path(local_path)
        if not local_path or not target.exists() or not target.is_dir():
            flash("Please provide an existing local directory containing Python (.py) files.", "danger")
            return render_template("projects/create_project.html")

        project_id = ProjectService.create_project(
            name=cleaned_name,
            root_path=target,
            description=description,
            version_label=version_label,
            source_type="local",
        )
        AnalysisService.run_project_analysis(project_id)
        flash(f"Project '{cleaned_name}' scanned and registered.", "success")
        return redirect(url_for("project.project_details", project_id=project_id))

    return render_template("projects/create_project.html")


@project_bp.route("/projects/<int:project_id>")
def project_details(project_id: int):
    """Display comprehensive project overview, risk table, and key metrics."""
    try:
        overview = AnalysisService.get_project_overview(project_id)
    except ValueError:
        flash("Project not found.", "warning")
        return redirect(url_for("project.list_projects"))
    return render_template("projects/project_details.html", overview=overview)


@project_bp.route("/projects/<int:project_id>/files")
def project_files(project_id: int):
    """Display directory structure tree and scanned file metrics."""
    project = ProjectService.get_project(project_id)
    if not project:
        flash("Project not found.", "warning")
        return redirect(url_for("project.list_projects"))

    files = FileService.list_project_files(project_id)
    tree = FileService.get_directory_tree(project_id)
    return render_template("projects/project_files.html", project=project, files=files, tree=tree)


@project_bp.route("/projects/<int:project_id>/delete", methods=["POST"])
def delete_project(project_id: int):
    """Delete a project and its extracted files."""
    if ProjectService.delete_project(project_id):
        flash("Project deleted.", "success")
    else:
        flash("Project could not be found.", "warning")
    return redirect(url_for("project.list_projects"))


@project_bp.route("/api/projects/<int:project_id>/files")
def api_project_files(project_id: int):
    """Return JSON list of files and functions for dynamic form controls."""
    files = FileModel.list_by_project(project_id)
    functions = FileModel.list_functions(project_id)
    return jsonify({"files": files, "functions": functions})
