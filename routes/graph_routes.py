"""Interactive Cytoscape dependency graph pages and JSON/export endpoints."""

from flask import Blueprint, Response, jsonify, render_template, request

from graph.graph_builder import build_file_neighborhood_graph
from graph.graph_exporter import export_dependencies_csv, export_graph_graphml, export_graph_json
from graph.graph_serializer import serialize_to_cytoscape
from models.analysis_model import AnalysisModel
from routes import resolve_project_context
from services.dependency_service import DependencyService
from services.file_service import FileService
from utils.validators import validate_graph_filter

graph_bp = Blueprint("graph", __name__)


@graph_bp.route("/graph")
def dependency_graph():
    """Main interactive Cytoscape dependency graph explorer."""
    projects, active = resolve_project_context()
    files = FileService.list_project_files(active["id"]) if active else []
    metrics = DependencyService.get_graph_metrics(active["id"]) if active else {}
    return render_template(
        "graph/dependency_graph.html",
        projects=projects,
        active_project=active,
        files=files,
        metrics=metrics,
    )


@graph_bp.route("/graph/file")
def file_dependency_graph():
    """Focused single-file neighborhood dependency graph."""
    projects, active = resolve_project_context()
    files = FileService.list_project_files(active["id"]) if active else []
    selected_file = request.args.get("file", "")
    if not selected_file and files:
        selected_file = files[0]["relative_path"]

    neighborhood = {}
    if active and selected_file:
        full_graph = DependencyService.build_graph_for_project(active["id"])
        neighborhood = build_file_neighborhood_graph(full_graph, selected_file)

    return render_template(
        "graph/file_dependency_graph.html",
        projects=projects,
        active_project=active,
        files=files,
        selected_file=selected_file,
        neighborhood=neighborhood,
    )


@graph_bp.route("/graph/functions")
def function_dependency_graph():
    """Interactive function-level call graph explorer."""
    projects, active = resolve_project_context()
    files = FileService.list_project_files(active["id"]) if active else []
    selected_file = request.args.get("file", "")
    payload = (
        DependencyService.get_function_graph_payload(active["id"], focus_file=selected_file)
        if active
        else {"elements": {"nodes": [], "edges": []}, "edges_table": []}
    )
    return render_template(
        "graph/function_dependency_graph.html",
        projects=projects,
        active_project=active,
        files=files,
        selected_file=selected_file,
        function_edges=payload.get("edges_table", []),
    )


@graph_bp.route("/api/graph/<int:project_id>")
def api_dependency_graph(project_id: int):
    """Return Cytoscape JSON elements with optional filtering."""
    filter_mode = validate_graph_filter(request.args.get("filter", "all"))
    focus_file = request.args.get("focus_file", "").strip()
    module_prefix = request.args.get("module", "").strip()

    if request.args.get("neighborhood") == "1" and focus_file:
        full_graph = DependencyService.build_graph_for_project(project_id)
        nb = build_file_neighborhood_graph(full_graph, focus_file)
        risk_by_path = {r["file_path"]: r for r in AnalysisModel.list_risk_by_project(project_id)}
        payload = serialize_to_cytoscape(nb["graph"], roles=nb["roles"], risk_by_path=risk_by_path)
        payload["neighborhood"] = {
            "outgoing": nb.get("outgoing", []),
            "direct_dependents": nb.get("direct_dependents", []),
            "indirect_dependents": nb.get("indirect_dependents", []),
        }
        return jsonify(payload)

    payload = DependencyService.get_cytoscape_payload(
        project_id=project_id,
        filter_mode=filter_mode,
        focus_file=focus_file,
        module_prefix=module_prefix,
    )
    return jsonify(payload)


@graph_bp.route("/api/graph/<int:project_id>/functions")
def api_function_graph(project_id: int):
    """Return Cytoscape JSON elements for function call relationships."""
    focus_file = request.args.get("focus_file", "").strip()
    payload = DependencyService.get_function_graph_payload(project_id, focus_file=focus_file)
    return jsonify(payload)


@graph_bp.route("/graph/<int:project_id>/export/<fmt>")
def export_graph(project_id: int, fmt: str):
    """Export project dependency graph in JSON, GraphML, or CSV format."""
    graph = DependencyService.build_graph_for_project(project_id)
    fmt_clean = fmt.lower()
    if fmt_clean == "json":
        content = export_graph_json(graph)
        return Response(
            content,
            mimetype="application/json",
            headers={"Content-Disposition": f"attachment; filename=project_{project_id}_graph.json"},
        )
    if fmt_clean == "graphml":
        content = export_graph_graphml(graph)
        return Response(
            content,
            mimetype="application/xml",
            headers={"Content-Disposition": f"attachment; filename=project_{project_id}_graph.graphml"},
        )
    deps = DependencyService.get_project_dependencies(project_id)
    csv_text = export_dependencies_csv(deps)
    return Response(
        csv_text,
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename=project_{project_id}_dependencies.csv"},
    )
