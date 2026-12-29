"""Scan execution routes."""

from flask import Blueprint, flash, jsonify, redirect, request, url_for

from services.analysis_service import AnalysisService

scan_bp = Blueprint("scan", __name__)


@scan_bp.route("/scan/<int:project_id>/run", methods=["POST"])
def run_scan(project_id: int):
    """Trigger a fresh AST scan & dependency analysis on an existing project."""
    try:
        result = AnalysisService.run_project_analysis(project_id)
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return jsonify(
                {
                    "status": "completed",
                    "analysis_id": result["analysis_id"],
                    "stats": result["scan"]["stats"],
                }
            )
        flash("Fresh AST scan and dependency analysis completed.", "success")
    except Exception as exc:
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return jsonify({"status": "error", "message": str(exc)}), 400
        flash(f"Scan failed: {exc}", "danger")
    return redirect(url_for("project.project_details", project_id=project_id))
