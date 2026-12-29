"""End-to-end static analysis orchestrator combining scanner, AST, graph, cycles, risk, and Pandas summaries."""

from pathlib import Path
from typing import Any

import pandas as pd

from analyzer.circular_dependency_detector import detect_circular_dependencies
from analyzer.complexity_analyzer import analyze_complexity
from analyzer.dependency_analyzer import analyze_dependencies
from analyzer.dependency_graph import build_dependency_graph
from analyzer.function_dependency_analyzer import build_function_dependency_graph
from analyzer.risk_analyzer import analyze_risk
from scanner.scan_engine import ScanEngine


class AnalysisEngine:
    """Runs the complete non-executing static analysis pipeline on a Python project."""

    def __init__(self) -> None:
        self.scan_engine = ScanEngine()

    def analyze_directory(
        self,
        root_dir: Path | str,
        change_counts: dict[str, int] | None = None,
    ) -> dict[str, Any]:
        """Scan directory, resolve dependencies, build graphs, detect cycles, and score risks."""
        scan_result = self.scan_engine.run_scan(root_dir)
        return self.analyze_scan_result(scan_result, change_counts=change_counts)

    def analyze_scan_result(
        self,
        scan_result: dict[str, Any],
        change_counts: dict[str, int] | None = None,
    ) -> dict[str, Any]:
        """Run dependency, cycle, complexity, function-graph, and risk passes on a scan payload."""
        files = scan_result["files"]
        dep_result = analyze_dependencies(files)
        dependencies = dep_result["dependencies"]
        local_dependencies = dep_result["local_dependencies"]

        graph = build_dependency_graph(files, dependencies)
        cycle_info = detect_circular_dependencies(graph)

        # Mark circular flag back onto raw dependency dicts for DB persistence
        cycle_edges_set = set(cycle_info["cycle_edges"])
        for dep in dependencies:
            if dep.get("is_local") and (dep["source_path"], dep.get("target_path", "")) in cycle_edges_set:
                dep["is_circular"] = True

        all_functions: list[dict[str, Any]] = []
        for file_info in files:
            for fn in file_info.get("functions", []):
                enriched = dict(fn)
                enriched["relative_path"] = file_info["relative_path"]
                all_functions.append(enriched)

        fn_graph_info = build_function_dependency_graph(files, all_functions, dependencies)
        complexity_info = analyze_complexity(files)
        risk_info = analyze_risk(
            graph=graph,
            complexity_by_path=complexity_info["by_path"],
            cycle_nodes=cycle_info["cycle_nodes"],
            change_counts=change_counts,
        )

        # Pandas summary DataFrame for clean tabular stats and CSV/PDF reporting
        if risk_info["risk_results"]:
            df = pd.DataFrame(
                [
                    {
                        "file_path": r["file_path"],
                        "risk_score": r["risk_score"],
                        "risk_level": r["risk_level"],
                        "fan_in": r["fan_in"],
                        "fan_out": r["fan_out"],
                        "transitive_dependents": r["transitive_dependents"],
                        "complexity": r["complexity_score"],
                        "in_cycle": bool(r["cycle_involvement"]),
                    }
                    for r in risk_info["risk_results"]
                ]
            )
            pandas_summary = {
                "mean_risk": round(float(df["risk_score"].mean()), 2),
                "median_risk": round(float(df["risk_score"].median()), 2),
                "mean_fan_in": round(float(df["fan_in"].mean()), 2),
                "mean_fan_out": round(float(df["fan_out"].mean()), 2),
                "risk_distribution": df["risk_level"].value_counts().to_dict(),
            }
        else:
            pandas_summary = {
                "mean_risk": 0.0,
                "median_risk": 0.0,
                "mean_fan_in": 0.0,
                "mean_fan_out": 0.0,
                "risk_distribution": {},
            }

        return {
            "scan": scan_result,
            "files": files,
            "dependencies": dependencies,
            "local_dependencies": local_dependencies,
            "stdlib_modules": dep_result["stdlib_modules"],
            "external_modules": dep_result["external_modules"],
            "graph": graph,
            "function_graph": fn_graph_info["graph"],
            "function_edges": fn_graph_info["edges"],
            "cycles": cycle_info,
            "complexity": complexity_info,
            "risk": risk_info,
            "pandas_summary": pandas_summary,
        }
