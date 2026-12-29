"""Risk scoring, hotspot detection, and engineering recommendations routes."""

from flask import Blueprint, render_template

from routes import resolve_project_context
from services.analysis_service import AnalysisService

risk_bp = Blueprint("risk", __name__)


@risk_bp.route("/risk")
def risk_analysis():
    """Display module risk scores, factor breakdowns, and architectural hotspots."""
    projects, active = resolve_project_context()
    overview = AnalysisService.get_project_overview(active["id"]) if active else None
    return render_template(
        "analysis/risk_analysis.html",
        projects=projects,
        active_project=active,
        overview=overview,
    )


@risk_bp.route("/recommendations")
def recommendations():
    """Display prioritized testing, decoupling, and risk-mitigation recommendations."""
    projects, active = resolve_project_context()
    overview = AnalysisService.get_project_overview(active["id"]) if active else None
    return render_template(
        "recommendations/recommendations.html",
        projects=projects,
        active_project=active,
        overview=overview,
    )
