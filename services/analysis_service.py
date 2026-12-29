"""Core project analysis service bridging AnalysisEngine and SQLite persistence."""

from typing import Any, Optional

from analyzer.analysis_engine import AnalysisEngine
from models.analysis_model import AnalysisModel
from models.change_model import ChangeModel
from models.dependency_model import DependencyModel
from models.file_model import FileModel
from models.impact_model import ImpactModel
from models.project_model import ProjectModel
from models.report_model import ReportModel
from recommendations.recommendation_engine import build_recommendations
from services.dependency_service import DependencyService


class AnalysisService:
    """Executes full static analysis, stores history, and computes dashboard analytics."""

    @staticmethod
    def _collect_historical_change_counts(project_id: int) -> dict[str, int]:
        """Count how many tracked changes touched each file across comparison runs."""
        counts: dict[str, int] = {}
        rows = ChangeModel.list_by_pair(project_id, project_id)
        for r in rows:
            counts[r["file_path"]] = counts.get(r["file_path"], 0) + 1
        return counts

    @staticmethod
    def run_project_analysis(project_id: int, analysis_type: str = "full_scan") -> dict[str, Any]:
        """Run full AST + dependency + cycle + risk analysis on a project and persist results."""
        project = ProjectModel.get_by_id(project_id)
        if not project:
            raise ValueError(f"Project {project_id} not found.")

        engine = AnalysisEngine()
        change_counts = AnalysisService._collect_historical_change_counts(project_id)
        result = engine.analyze_directory(project["root_path"], change_counts=change_counts)

        scan_stats = result["scan"]["stats"]
        path_to_id = FileModel.replace_project_files(project_id, result["files"])
        ProjectModel.update_scan_stats(
            project_id=project_id,
            file_count=scan_stats["file_count"],
            total_loc=scan_stats["total_loc"],
            total_functions=scan_stats["total_functions"],
            total_classes=scan_stats["total_classes"],
        )

        risk_info = result["risk"]
        cycle_info = result["cycles"]
        local_deps = result["local_dependencies"]
        all_deps = result["dependencies"]

        summary_payload = {
            "stdlib_modules": result["stdlib_modules"],
            "external_modules": result["external_modules"],
            "pandas_summary": result["pandas_summary"],
            "cycles": cycle_info["cycles"],
            "hotspots": [h["file_path"] for h in risk_info["hotspots"]],
            "syntax_errors": scan_stats["syntax_errors"],
        }

        analysis_id = AnalysisModel.create(
            project_id=project_id,
            analysis_type=analysis_type,
            total_files=scan_stats["file_count"],
            total_dependencies=len(all_deps),
            local_dependencies=len(local_deps),
            external_dependencies=len(all_deps) - len(local_deps),
            total_functions=scan_stats["total_functions"],
            total_classes=scan_stats["total_classes"],
            circular_count=cycle_info["cycle_count"],
            high_risk_count=risk_info["high_risk_count"],
            avg_risk_score=risk_info["avg_risk_score"],
            max_risk_score=risk_info["max_risk_score"],
            summary_data=summary_payload,
        )

        DependencyModel.replace_project_dependencies(
            project_id=project_id,
            dependencies_data=all_deps,
            path_to_id=path_to_id,
            analysis_id=analysis_id,
        )

        AnalysisModel.save_risk_results(
            project_id=project_id,
            analysis_id=analysis_id,
            risk_items=risk_info["risk_results"],
        )

        result["analysis_id"] = analysis_id
        result["project"] = ProjectModel.get_by_id(project_id)
        return result

    @staticmethod
    def get_project_overview(project_id: int) -> dict[str, Any]:
        """Gather comprehensive stored analysis details for a project."""
        project = ProjectModel.get_by_id(project_id)
        if not project:
            raise ValueError(f"Project {project_id} not found.")

        files = FileModel.list_by_project(project_id)
        functions = FileModel.list_functions(project_id)
        classes = FileModel.list_classes(project_id)
        dependencies = DependencyModel.list_by_project(project_id)
        local_deps = [d for d in dependencies if d["is_local"]]
        risk_results = AnalysisModel.list_risk_by_project(project_id)
        cycles = DependencyService.get_circular_dependencies(project_id)
        graph_metrics = DependencyService.get_graph_metrics(project_id)
        latest_analysis = AnalysisModel.get_latest_for_project(project_id)
        impacts = ImpactModel.list_by_project(project_id, limit=25)
        recommendations = build_recommendations(
            risk_results=risk_results,
            cycles=cycles["cycles"],
            impact_records=impacts,
        )

        return {
            "project": project,
            "files": files,
            "functions": functions,
            "classes": classes,
            "dependencies": dependencies,
            "local_dependencies": local_deps,
            "external_dependencies": [d for d in dependencies if not d["is_local"]],
            "risk_results": risk_results,
            "hotspots": [r for r in risk_results if r["risk_score"] >= 50.0 or r["fan_in"] >= 2],
            "cycles": cycles,
            "graph_metrics": graph_metrics,
            "latest_analysis": latest_analysis,
            "recent_impacts": impacts,
            "recommendations": recommendations,
        }

    @staticmethod
    def get_dashboard_summary() -> dict[str, Any]:
        """Aggregate platform-wide metrics for the Engineering Dashboard."""
        projects = ProjectModel.list_all()
        total_projects = len(projects)
        total_files = FileModel.count_all()
        total_local_deps = DependencyModel.count_all_local()
        high_risk_modules = AnalysisModel.count_high_risk_modules()
        recent_analyses = AnalysisModel.list_history(limit=12)
        recent_reports = ReportModel.list_all()[:5]

        # Chart data: projects by file count & max risk score
        chart_projects = [
            {
                "name": f"{p['name']} ({p['version_label']})",
                "files": int(p.get("file_count") or 0),
                "deps": int(p.get("local_dep_count") or 0),
                "max_risk": round(float(p.get("latest_max_risk") or 0.0), 1),
            }
            for p in projects[:8]
        ]

        return {
            "total_projects": total_projects,
            "total_files": total_files,
            "total_local_deps": total_local_deps,
            "high_risk_modules": high_risk_modules,
            "projects": projects,
            "recent_analyses": recent_analyses,
            "recent_reports": recent_reports,
            "chart_projects": chart_projects,
        }

    @staticmethod
    def compare_analysis_history(first_id: int, second_id: int) -> Optional[dict[str, Any]]:
        """Compare two historical analysis snapshots to show trend deltas."""
        a1 = AnalysisModel.get_by_id(first_id)
        a2 = AnalysisModel.get_by_id(second_id)
        if not a1 or not a2:
            return None
        return {
            "baseline": a1,
            "current": a2,
            "deltas": {
                "files": int(a2["total_files"]) - int(a1["total_files"]),
                "local_dependencies": int(a2["local_dependencies"]) - int(a1["local_dependencies"]),
                "functions": int(a2["total_functions"]) - int(a1["total_functions"]),
                "circular_count": int(a2["circular_count"]) - int(a1["circular_count"]),
                "high_risk_count": int(a2["high_risk_count"]) - int(a1["high_risk_count"]),
                "avg_risk_score": round(float(a2["avg_risk_score"]) - float(a1["avg_risk_score"]), 2),
            },
        }
