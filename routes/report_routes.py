"""PDF report generation, HTML preview, and CSV/JSON export routes."""

from pathlib import Path

from flask import Blueprint, Response, flash, redirect, render_template, request, send_file, url_for

from models.project_model import ProjectModel
from models.report_model import ReportModel
from routes import resolve_project_context
from services.analysis_service import AnalysisService
from services.report_service import ReportService

report_bp = Blueprint("report", __name__)


@report_bp.route("/reports")
def reports_list():
    """List generated PDF reports and export tools."""
    projects, active = resolve_project_context()
    reports = ReportModel.list_all()
    return render_template(
        "reports/reports.html",
        projects=projects,
        active_project=active,
        reports=reports,
    )


@report_bp.route("/reports/generate", methods=["POST"])
def generate_report():
    """Generate a ReportLab PDF engineering report for the selected project."""
    project_id = request.form.get("project_id", type=int)
    custom_title = (request.form.get("title") or "").strip()
    if not project_id:
        flash("Please select a project to generate a report.", "warning")
        return redirect(url_for("report.reports_list"))

    try:
        meta = ReportService.generate_pdf_report(project_id=project_id, custom_title=custom_title)
        flash("PDF impact report generated successfully.", "success")
        return redirect(url_for("report.report_preview", report_id=meta["report_id"]))
    except Exception as exc:
        flash(f"Failed to generate PDF report: {exc}", "danger")
        return redirect(url_for("report.reports_list"))


@report_bp.route("/reports/<int:report_id>/preview")
def report_preview(report_id: int):
    """Render an HTML executive preview alongside PDF download button."""
    report = ReportModel.get_by_id(report_id)
    if not report:
        flash("Report not found.", "warning")
        return redirect(url_for("report.reports_list"))

    overview = AnalysisService.get_project_overview(int(report["project_id"]))
    return render_template("reports/report_preview.html", report=report, overview=overview)


@report_bp.route("/reports/<int:report_id>/download")
def download_report(report_id: int):
    """Serve generated ReportLab PDF report as a file download."""
    report = ReportModel.get_by_id(report_id)
    if not report:
        flash("Report not found.", "warning")
        return redirect(url_for("report.reports_list"))

    file_path = Path(report["file_path"])
    if not file_path.exists():
        flash("PDF file is missing on disk; please regenerate it.", "warning")
        return redirect(url_for("report.reports_list"))

    return send_file(file_path, as_attachment=True, download_name=file_path.name)


@report_bp.route("/reports/<int:project_id>/export-csv")
def export_csv(project_id: int):
    """Export dependency table as CSV using Pandas."""
    if not ProjectModel.get_by_id(project_id):
        flash("Project not found.", "warning")
        return redirect(url_for("report.reports_list"))
    csv_text, filename = ReportService.export_dependencies_as_csv(project_id)
    return Response(
        csv_text,
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@report_bp.route("/reports/<int:project_id>/export-json")
def export_json(project_id: int):
    """Export full dependency and risk overview as JSON."""
    if not ProjectModel.get_by_id(project_id):
        flash("Project not found.", "warning")
        return redirect(url_for("report.reports_list"))
    json_text, filename = ReportService.export_overview_as_json(project_id)
    return Response(
        json_text,
        mimetype="application/json",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@report_bp.route("/reports/<int:report_id>/delete", methods=["POST"])
def delete_report(report_id: int):
    """Delete a stored report metadata entry and file."""
    report = ReportModel.get_by_id(report_id)
    if report:
        pdf_path = Path(report["file_path"])
        if pdf_path.exists():
            pdf_path.unlink(missing_ok=True)
        ReportModel.delete(report_id)
        flash("Report removed.", "success")
    return redirect(url_for("report.reports_list"))
