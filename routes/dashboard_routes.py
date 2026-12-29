"""Engineering dashboard routes."""

from flask import Blueprint, render_template

from services.analysis_service import AnalysisService

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
def dashboard():
    """Render global metrics, high-risk highlights, and recent analysis history."""
    summary = AnalysisService.get_dashboard_summary()
    return render_template("dashboard.html", summary=summary)
