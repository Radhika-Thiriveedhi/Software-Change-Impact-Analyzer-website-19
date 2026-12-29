"""Change impact calculation service producing blast-radius tables and graph highlights."""

from typing import Any

from analyzer.impact_analyzer import analyze_change_impact
from graph.graph_serializer import serialize_to_cytoscape
from models.analysis_model import AnalysisModel
from models.file_model import FileModel
from models.impact_model import ImpactModel
from models.project_model import ProjectModel
from recommendations.testing_recommendations import generate_testing_recommendations
from services.dependency_service import DependencyService


class ImpactService:
    """Computes and persists direct/indirect/function-level change impact results."""

    @staticmethod
    def simulate_impact(
        project_id: int,
        target_files: list[str],
        target_function: str = "",
        persist: bool = True,
    ) -> dict[str, Any]:
        project = ProjectModel.get_by_id(project_id)
        if not project:
            raise ValueError(f"Project {project_id} not found.")

        graph = DependencyService.build_graph_for_project(project_id)
        fn_payload = DependencyService.get_function_graph_payload(project_id)
        files = FileModel.list_by_project(project_id)
        functions = FileModel.list_functions(project_id)
        deps = DependencyService.get_project_dependencies(project_id, local_only=True)

        from analyzer.function_dependency_analyzer import build_function_dependency_graph

        fn_graph = build_function_dependency_graph(files, functions, deps)["graph"]
        impact = analyze_change_impact(
            graph=graph,
            target_files=target_files,
            function_graph=fn_graph,
            target_function=target_function or None,
        )

        # Build role map for Cytoscape blast-radius graph
        roles: dict[str, str] = {}
        for node in graph.nodes():
            if node in impact["target_files"]:
                roles[node] = "selected"
            elif node in impact["direct_affected"]:
                roles[node] = "direct"
            elif node in impact["indirect_affected"]:
                roles[node] = "indirect"
            else:
                roles[node] = "normal"

        risk_rows = AnalysisModel.list_risk_by_project(project_id)
        risk_by_path = {r["file_path"]: r for r in risk_rows}
        cyto_graph = serialize_to_cytoscape(graph, roles=roles, risk_by_path=risk_by_path)
        testing_recs = generate_testing_recommendations(risk_rows, impact_records=impact["impact_records"])

        if persist and impact["target_files"]:
            latest = AnalysisModel.get_latest_for_project(project_id)
            analysis_id = int(latest["id"]) if latest else None
            ImpactModel.save_results(
                project_id=project_id,
                analysis_id=analysis_id,
                target_file_path=", ".join(impact["target_files"]),
                impacts=impact["impact_records"],
            )

        return {
            "project": project,
            "impact": impact,
            "cytoscape": cyto_graph,
            "testing_recommendations": testing_recs,
            "function_edges_count": len(fn_payload.get("edges_table", [])),
        }
