"""Comparison package exports."""

from comparison.added_file_detector import detect_added_files
from comparison.code_diff_analyzer import analyze_code_diff
from comparison.deleted_file_detector import detect_deleted_files
from comparison.file_comparator import compare_single_file
from comparison.function_diff_analyzer import analyze_function_diff
from comparison.import_diff_analyzer import analyze_import_diff
from comparison.modified_file_detector import detect_modified_files
from comparison.version_comparator import compare_analyzed_projects, compare_project_versions

__all__ = [
    "analyze_code_diff",
    "analyze_function_diff",
    "analyze_import_diff",
    "compare_analyzed_projects",
    "compare_project_versions",
    "compare_single_file",
    "detect_added_files",
    "detect_deleted_files",
    "detect_modified_files",
]
