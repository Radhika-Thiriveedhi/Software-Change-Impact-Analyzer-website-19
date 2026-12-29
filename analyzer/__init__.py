"""Analyzer package exports."""

from analyzer.analysis_engine import AnalysisEngine
from analyzer.ast_analyzer import analyze_file, analyze_source
from analyzer.change_detector import detect_file_changes
from analyzer.change_propagation_analyzer import trace_change_propagation
from analyzer.circular_dependency_detector import detect_circular_dependencies
from analyzer.complexity_analyzer import analyze_complexity
from analyzer.dependency_analyzer import analyze_dependencies
from analyzer.dependency_graph import build_dependency_graph
from analyzer.function_dependency_analyzer import build_function_dependency_graph, find_affected_functions
from analyzer.impact_analyzer import analyze_change_impact
from analyzer.module_resolver import ModuleResolver
from analyzer.reverse_dependency_analyzer import find_reverse_dependencies
from analyzer.risk_analyzer import analyze_risk, classify_risk_level

__all__ = [
    "AnalysisEngine",
    "ModuleResolver",
    "analyze_change_impact",
    "analyze_complexity",
    "analyze_dependencies",
    "analyze_file",
    "analyze_risk",
    "analyze_source",
    "build_dependency_graph",
    "build_function_dependency_graph",
    "classify_risk_level",
    "detect_circular_dependencies",
    "detect_file_changes",
    "find_affected_functions",
    "find_reverse_dependencies",
    "trace_change_propagation",
]
