"""ZIP project upload and scan progress routes."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from services.analysis_service import AnalysisService
from services.project_service import ProjectService
from services.upload_service import UploadService
from utils.zip_extractor import ZipValidationError

upload_bp = Blueprint("upload", __name__)


@upload_bp.route("/upload", methods=["GET", "POST"])
def upload_project():
    """Render upload page and handle Python project ZIP uploads."""
    if request.method == "POST":
        archive = request.files.get("project_zip")
        project_name = (request.form.get("project_name") or "").strip()
        description = (request.form.get("description") or "").strip()
        version_label = (request.form.get("version_label") or "v1.0").strip()

        try:
            upload_info = UploadService.handle_zip_upload(
                uploaded_file=archive,
                project_name=project_name,
                description=description,
                version_label=version_label,
            )
            project_id = upload_info["project_id"]
            AnalysisService.run_project_analysis(project_id)
            flash(
                f"Archive extracted ({upload_info['extracted_files']} files) and analyzed cleanly.",
                "success",
            )
            return redirect(url_for("upload.scan_progress", project_id=project_id))
        except ZipValidationError as exc:
            flash(str(exc), "danger")
        except Exception as exc:
            flash(f"Upload failed: {exc}", "danger")

    return render_template("upload/upload_project.html")


@upload_bp.route("/upload/progress/<int:project_id>")
def scan_progress(project_id: int):
    """Display scan completion summary and navigation shortcuts into analysis views."""
    project = ProjectService.get_project(project_id)
    if not project:
        flash("Project not found.", "warning")
        return redirect(url_for("upload.upload_project"))
    overview = AnalysisService.get_project_overview(project_id)
    return render_template("upload/scan_progress.html", overview=overview)
