"""Analysis history and longitudinal trend comparison routes."""

from flask import Blueprint, render_template, request

from models.analysis_model import AnalysisModel
from models.project_model import ProjectModel
from services.analysis_service import AnalysisService

history_bp = Blueprint("history", __name__)


@history_bp.route("/history")
def analysis_history():
    """List past analysis executions and allow side-by-side historical delta comparison."""
    projects = ProjectModel.list_all()
    filter_project_id = request.args.get("project_id", type=int)
    history = AnalysisModel.list_history(project_id=filter_project_id, limit=60)

    first_id = request.args.get("first_id", type=int)
    second_id = request.args.get("second_id", type=int)
    delta_comparison = None
    if first_id and second_id and first_id != second_id:
        delta_comparison = AnalysisService.compare_analysis_history(first_id, second_id)

    return render_template(
        "history/analysis_history.html",
        projects=projects,
        filter_project_id=filter_project_id,
        history=history,
        first_id=first_id,
        second_id=second_id,
        delta_comparison=delta_comparison,
    )
