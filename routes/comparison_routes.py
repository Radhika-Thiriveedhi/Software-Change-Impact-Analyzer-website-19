"""Version-to-version comparison, code diff, and downstream affected files routes."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from models.project_model import ProjectModel
from services.analysis_service import AnalysisService
from services.comparison_service import ComparisonService
from services.upload_service import UploadService
from utils.validators import validate_comparison_pair
from utils.zip_extractor import ZipValidationError

comparison_bp = Blueprint("comparison", __name__)


@comparison_bp.route("/compare", methods=["GET", "POST"])
def compare_versions():
    """Select two existing project versions or upload old & new ZIP archives to compare."""
    projects = ProjectModel.list_all()

    if request.method == "POST":
        mode = request.form.get("mode", "existing")
        if mode == "upload_pair":
            old_zip = request.files.get("old_zip")
            new_zip = request.files.get("new_zip")
            base_name = (request.form.get("project_name") or "Compared Project").strip()
            try:
                old_info = UploadService.handle_zip_upload(old_zip, f"{base_name}", version_label="old")
                new_info = UploadService.handle_zip_upload(new_zip, f"{base_name}", version_label="new")
                AnalysisService.run_project_analysis(old_info["project_id"])
                AnalysisService.run_project_analysis(new_info["project_id"])
                return redirect(
                    url_for(
                        "comparison.comparison_results",
                        base_id=old_info["project_id"],
                        target_id=new_info["project_id"],
                    )
                )
            except ZipValidationError as exc:
                flash(str(exc), "danger")
                return render_template("comparison/compare_versions.html", projects=projects)
            except Exception as exc:
                flash(f"ZIP comparison upload failed: {exc}", "danger")
                return render_template("comparison/compare_versions.html", projects=projects)

        base_id = request.form.get("base_project_id", type=int)
        target_id = request.form.get("target_project_id", type=int)
        ok, err = validate_comparison_pair(base_id, target_id)
        if not ok:
            flash(err, "warning")
            return render_template("comparison/compare_versions.html", projects=projects)

        return redirect(url_for("comparison.comparison_results", base_id=base_id, target_id=target_id))

    return render_template("comparison/compare_versions.html", projects=projects)


@comparison_bp.route("/compare/sample-demo", methods=["POST"])
def compare_sample_demo():
    """One-click launch comparing built-in Ecommerce Backend v1.0 vs v2.0."""
    base_id, target_id = ComparisonService.prepare_sample_comparison_pair()
    flash("Prepared Ecommerce Backend v1.0 vs v2.0 comparison.", "success")
    return redirect(url_for("comparison.comparison_results", base_id=base_id, target_id=target_id))


def _load_comparison_or_redirect():
    base_id = request.args.get("base_id", type=int)
    target_id = request.args.get("target_id", type=int)
    ok, err = validate_comparison_pair(base_id, target_id)
    if not ok:
        flash(err, "warning")
        return None
    try:
        return ComparisonService.compare_projects(base_id, target_id, persist=(request.args.get("persist") == "1"))
    except ValueError as exc:
        flash(str(exc), "danger")
        return None


@comparison_bp.route("/compare/results")
def comparison_results():
    """Render high-level comparison metrics, added/deleted/modified lists, and downstream impact."""
    base_id = request.args.get("base_id", type=int)
    target_id = request.args.get("target_id", type=int)
    ok, err = validate_comparison_pair(base_id, target_id)
    if not ok:
        flash(err, "warning")
        return redirect(url_for("comparison.compare_versions"))
    try:
        comparison = ComparisonService.compare_projects(base_id, target_id, persist=True)
    except ValueError as exc:
        flash(str(exc), "danger")
        return redirect(url_for("comparison.compare_versions"))
    return render_template("comparison/comparison_results.html", comparison=comparison)


@comparison_bp.route("/compare/changes")
def code_changes():
    """Render line-level unified diffs, AST function diffs, and import diffs."""
    comparison = _load_comparison_or_redirect()
    if comparison is None:
        return redirect(url_for("comparison.compare_versions"))
    selected_file = request.args.get("file", "")
    return render_template(
        "comparison/code_changes.html",
        comparison=comparison,
        selected_file=selected_file,
    )


@comparison_bp.route("/compare/affected")
def affected_files():
    """Render downstream affected modules resulting from all version changes."""
    comparison = _load_comparison_or_redirect()
    if comparison is None:
        return redirect(url_for("comparison.compare_versions"))
    return render_template("comparison/affected_files.html", comparison=comparison)
