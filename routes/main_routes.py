"""Main landing and sample-import routes."""

from flask import Blueprint, flash, jsonify, redirect, render_template, url_for

from models.project_model import ProjectModel
from services.analysis_service import AnalysisService
from services.project_service import ProjectService

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Render ImpactScope landing overview with quick sample importers and recent stats."""
    summary = AnalysisService.get_dashboard_summary()
    return render_template("index.html", summary=summary)


@main_bp.route("/load-sample/<sample_key>", methods=["POST"])
def load_sample(sample_key: str):
    """One-click import and full AST analysis of a built-in sample Python repository."""
    if sample_key not in ("ecommerce_app", "student_portal"):
        flash("Unknown sample project requested.", "danger")
        return redirect(url_for("main.index"))

    try:
        project_id, _ = ProjectService.create_from_sample(sample_key, version_label="v1.0")
        AnalysisService.run_project_analysis(project_id)
        project = ProjectModel.get_by_id(project_id)
        flash(f"Loaded and analyzed '{project['name']}' successfully.", "success")
        return redirect(url_for("project.project_details", project_id=project_id))
    except Exception as exc:
        flash(f"Failed to load sample project: {exc}", "danger")
        return redirect(url_for("main.index"))


@main_bp.route("/health")
def health():
    """Lightweight health check endpoint."""
    return jsonify({"status": "ok", "app": "ImpactScope"})
