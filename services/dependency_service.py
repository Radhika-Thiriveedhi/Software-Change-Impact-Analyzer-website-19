"""Dependency query and graph reconstruction service."""

from typing import Any

import networkx as nx

from analyzer.circular_dependency_detector import detect_circular_dependencies
from analyzer.dependency_graph import build_dependency_graph
from analyzer.function_dependency_analyzer import build_function_dependency_graph
from graph.graph_filter import filter_dependency_graph
from graph.graph_metrics import compute_graph_metrics
from graph.graph_serializer import serialize_function_graph_to_cytoscape, serialize_to_cytoscape
from models.analysis_model import AnalysisModel
from models.dependency_model import DependencyModel
from models.file_model import FileModel


class DependencyService:
    """Rebuilds dependency graphs from SQLite records and exposes Cytoscape/metric views."""

    @staticmethod
    def get_project_dependencies(project_id: int, local_only: bool = False) -> list[dict[str, Any]]:
        return DependencyModel.list_by_project(project_id, local_only=local_only)

    @staticmethod
    def build_graph_for_project(project_id: int) -> nx.DiGraph:
        files = FileModel.list_by_project(project_id)
        deps = DependencyModel.list_by_project(project_id, local_only=True)
        return build_dependency_graph(files, deps)

    @staticmethod
    def get_cytoscape_payload(
        project_id: int,
        filter_mode: str = "all",
        focus_file: str = "",
        module_prefix: str = "",
    ) -> dict[str, Any]:
        graph = DependencyService.build_graph_for_project(project_id)
        filtered = filter_dependency_graph(
            graph,
            filter_mode=filter_mode,
            focus_file=focus_file,
            module_prefix=module_prefix,
        )
        risk_rows = AnalysisModel.list_risk_by_project(project_id)
        risk_by_path = {r["file_path"]: r for r in risk_rows}
        payload = serialize_to_cytoscape(
            filtered["graph"],
            roles=filtered["roles"],
            risk_by_path=risk_by_path,
        )
        payload["metrics"] = compute_graph_metrics(filtered["graph"])
        payload["filter_mode"] = filtered["mode"]
        return payload

    @staticmethod
    def get_function_graph_payload(project_id: int, focus_file: str = "") -> dict[str, Any]:
        files = FileModel.list_by_project(project_id)
        functions = FileModel.list_functions(project_id)
        deps = DependencyModel.list_by_project(project_id, local_only=True)
        fn_info = build_function_dependency_graph(files, functions, deps)
        payload = serialize_function_graph_to_cytoscape(fn_info["graph"], focus_file=focus_file)
        payload["edges_table"] = fn_info["edges"]
        return payload

    @staticmethod
    def get_circular_dependencies(project_id: int) -> dict[str, Any]:
        graph = DependencyService.build_graph_for_project(project_id)
        return detect_circular_dependencies(graph)

    @staticmethod
    def get_graph_metrics(project_id: int) -> dict[str, Any]:
        graph = DependencyService.build_graph_for_project(project_id)
        return compute_graph_metrics(graph)
