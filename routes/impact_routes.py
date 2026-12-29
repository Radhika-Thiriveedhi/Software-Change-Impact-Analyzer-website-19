"""Change impact analysis and blast-radius simulation routes."""

from flask import Blueprint, jsonify, render_template, request

from models.file_model import FileModel
from routes import resolve_project_context
from services.file_service import FileService
from services.impact_service import ImpactService

impact_bp = Blueprint("impact", __name__)


@impact_bp.route("/impact", methods=["GET", "POST"])
def impact_analysis():
    """Simulate change impact for selected modified Python files (and optional function)."""
    projects, active = resolve_project_context()
    files = FileService.list_project_files(active["id"]) if active else []
    functions = FileModel.list_functions(active["id"]) if active else []

    selected_files: list[str] = []
    target_function = ""
    simulation = None

    if request.method == "POST" and active:
        selected_files = [f for f in request.form.getlist("target_files") if f]
        single_file = (request.form.get("target_file") or "").strip()
        if single_file and single_file not in selected_files:
            selected_files.append(single_file)
        target_function = (request.form.get("target_function") or "").strip()
        if selected_files:
            simulation = ImpactService.simulate_impact(
                project_id=active["id"],
                target_files=selected_files,
                target_function=target_function,
                persist=True,
            )
    elif active and files:
        query_file = (request.args.get("file") or "").strip()
        target_function = (request.args.get("function") or "").strip()
        if query_file:
            selected_files = [query_file]
        else:
            # Default to highest fan-in file so the engineer immediately sees a meaningful blast radius
            by_fan_in = sorted(files, key=lambda f: (-int(f.get("fan_in", 0)), f["relative_path"]))
            selected_files = [by_fan_in[0]["relative_path"]]
        simulation = ImpactService.simulate_impact(
            project_id=active["id"],
            target_files=selected_files,
            target_function=target_function,
            persist=bool(query_file),
        )

    return render_template(
        "analysis/impact_analysis.html",
        projects=projects,
        active_project=active,
        files=files,
        functions=functions,
        selected_files=selected_files,
        target_function=target_function,
        simulation=simulation,
    )


@impact_bp.route("/api/impact/<int:project_id>", methods=["POST"])
def api_impact_analysis(project_id: int):
    """JSON endpoint for live impact simulation."""
    payload = request.get_json(silent=True) or {}
    target_files = payload.get("target_files") or []
    target_function = (payload.get("target_function") or "").strip()
    if isinstance(target_files, str):
        target_files = [target_files]

    result = ImpactService.simulate_impact(
        project_id=project_id,
        target_files=target_files,
        target_function=target_function,
        persist=bool(payload.get("persist", False)),
    )
    return jsonify(
        {
            "impact": result["impact"],
            "cytoscape": result["cytoscape"],
            "testing_recommendations": result["testing_recommendations"],
        }
    )
