"""REST JSON API endpoints for ImpactScope projects, overviews, and diagnostics."""

from flask import Blueprint, current_app, jsonify

from analyzer.coupling_auditor import rank_high_coupling_modules
from analyzer.blast_radius_metrics import format_blast_headline, summarize_portfolio_blast_radius, summarize_project_blast_profile
from analyzer.diagnostics import classify_dependency_density, summarize_portfolio_health
from analyzer.regression_priority import audit_project_regression_priority, format_regression_headline, summarize_portfolio_regression_priority
from services.analysis_service import AnalysisService
from services.project_service import ProjectService
from utils.security import audit_runtime_config

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/health")
def api_health():
    """Return portfolio health metrics and active runtime security status."""
    projects = ProjectService.list_projects()
    summary = summarize_portfolio_health(projects)
    return jsonify(
        {
            "ok": True,
            "app": current_app.config.get("APP_NAME", "ImpactScope"),
            "portfolio": summary,
            "security": audit_runtime_config(current_app.config),
        }
    )


@api_bp.route("/projects")
def api_projects():
    """List all analyzed projects in JSON form."""
    projects = ProjectService.list_projects()
    return jsonify({"ok": True, "count": len(projects), "projects": projects})


@api_bp.route("/projects/<int:project_id>/overview")
def api_project_overview(project_id: int):
    """Return complete project architecture overview or 404."""
    try:
        ov = AnalysisService.get_project_overview(project_id)
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 404
    gm = ov["graph_metrics"]
    return jsonify(
        {
            "ok": True,
            "project": ov["project"],
            "file_count": len(ov["files"]),
            "function_count": len(ov["functions"]),
            "dependency_count": len(ov["dependencies"]),
            "cycle_count": ov["cycles"]["cycle_count"],
            "density_label": classify_dependency_density(gm.get("node_count", 0), gm.get("edge_count", 0)),
            "top_coupling": rank_high_coupling_modules(ov["risk_results"], limit=5),
        }
    )


@api_bp.route("/diagnostics")
def api_diagnostics():
    """Return cross-project architecture diagnostics summary."""
    projects = ProjectService.list_projects()
    return jsonify({"ok": True, "diagnostics": summarize_portfolio_health(projects)})


@api_bp.route("/analytics/blast-radius")
def api_portfolio_blast_radius():
    """Return portfolio-wide blast-radius pressure analytics across projects."""
    projects = ProjectService.list_projects()
    profiles = []
    for prj in projects:
        ov = AnalysisService.get_project_overview(int(prj["id"]))
        profiles.append(summarize_project_blast_profile(prj, ov["risk_results"], ov["cycles"]["cycle_count"]))
    summary = summarize_portfolio_blast_radius(profiles)
    summary["headline"] = format_blast_headline(summary)
    return jsonify({"ok": True, "blast_analytics": summary, "projects": profiles})


@api_bp.route("/projects/<int:project_id>/blast-radius")
def api_project_blast_radius(project_id: int):
    """Return blast-radius pressure profile for a single analyzed project."""
    try:
        ov = AnalysisService.get_project_overview(project_id)
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 404
    profile = summarize_project_blast_profile(ov["project"], ov["risk_results"], ov["cycles"]["cycle_count"])
    return jsonify({"ok": True, "profile": profile})


@api_bp.route("/analytics/regression-priority")
def api_portfolio_regression_priority():
    """Return portfolio-wide QA regression testing priority across projects."""
    projects = ProjectService.list_projects()
    audits = []
    for prj in projects:
        ov = AnalysisService.get_project_overview(int(prj["id"]))
        audits.append(audit_project_regression_priority(prj, ov["risk_results"], ov["cycles"]["cycle_count"]))
    summary = summarize_portfolio_regression_priority(audits)
    summary["headline"] = format_regression_headline(summary)
    return jsonify({"ok": True, "regression_summary": summary, "projects": audits})


@api_bp.route("/projects/<int:project_id>/regression-priority")
def api_project_regression_priority(project_id: int):
    """Return prioritized QA test focus for a single analyzed project."""
    try:
        ov = AnalysisService.get_project_overview(project_id)
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 404
    audit = audit_project_regression_priority(ov["project"], ov["risk_results"], ov["cycles"]["cycle_count"])
    return jsonify({"ok": True, "audit": audit})
