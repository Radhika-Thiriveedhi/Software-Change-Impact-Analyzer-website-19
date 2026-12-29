"""Full project version comparator combining file diffs, AST symbol diffs, and downstream impact."""

from pathlib import Path
from typing import Any

from analyzer.analysis_engine import AnalysisEngine
from analyzer.impact_analyzer import analyze_change_impact
from comparison.added_file_detector import detect_added_files
from comparison.deleted_file_detector import detect_deleted_files
from comparison.file_comparator import compare_single_file
from comparison.modified_file_detector import detect_modified_files
from utils.file_handler import read_text_safe


def _ensure_source_text(file_info: dict[str, Any], root_path: Path | str | None = None) -> str:
    if "source_text" in file_info and file_info["source_text"] is not None:
        return file_info["source_text"]
    if root_path:
        candidate = Path(root_path) / file_info["relative_path"]
        if candidate.exists():
            return read_text_safe(candidate)
    return ""


def compare_project_versions(
    old_root: Path | str,
    new_root: Path | str,
) -> dict[str, Any]:
    """Compare two Python project directories (old vs new) end-to-end."""
    engine = AnalysisEngine()
    old_analysis = engine.analyze_directory(old_root)
    new_analysis = engine.analyze_directory(new_root)

    return compare_analyzed_projects(
        old_analysis=old_analysis,
        new_analysis=new_analysis,
        old_root=old_root,
        new_root=new_root,
    )


def compare_analyzed_projects(
    old_analysis: dict[str, Any],
    new_analysis: dict[str, Any],
    old_root: Path | str | None = None,
    new_root: Path | str | None = None,
) -> dict[str, Any]:
    """Compare two analyzed project structures and compute downstream affected modules."""
    old_files = old_analysis["files"]
    new_files = new_analysis["files"]

    added_records = detect_added_files(old_files, new_files)
    deleted_records = detect_deleted_files(old_files, new_files)
    modified_pairs = detect_modified_files(old_files, new_files)

    changes: list[dict[str, Any]] = []

    for item in added_records:
        new_txt = _ensure_source_text(item, new_root)
        changes.append(compare_single_file(item["relative_path"], "", new_txt, change_type="added"))

    for item in deleted_records:
        old_txt = _ensure_source_text(item, old_root)
        changes.append(compare_single_file(item["relative_path"], old_txt, "", change_type="deleted"))

    for old_item, new_item in modified_pairs:
        old_txt = _ensure_source_text(old_item, old_root)
        new_txt = _ensure_source_text(new_item, new_root)
        changes.append(compare_single_file(new_item["relative_path"], old_txt, new_txt, change_type="modified"))

    changes.sort(key=lambda c: ({"deleted": 0, "modified": 1, "added": 2}.get(c["change_type"], 3), c["file_path"]))

    # Compute downstream impact per changed file so cross-dependencies between changed files are captured
    new_changed_targets = [c["file_path"] for c in changes if c["change_type"] in ("modified", "added")]
    deleted_targets = [c["file_path"] for c in changes if c["change_type"] == "deleted"]

    all_impact_records: list[dict[str, Any]] = []
    for target_file in new_changed_targets:
        res = analyze_change_impact(
            graph=new_analysis["graph"],
            target_files=target_file,
            function_graph=new_analysis.get("function_graph"),
        )
        all_impact_records.extend(res.get("impact_records", []))

    for target_file in deleted_targets:
        res = analyze_change_impact(
            graph=old_analysis["graph"],
            target_files=target_file,
            function_graph=old_analysis.get("function_graph"),
        )
        all_impact_records.extend(res.get("impact_records", []))

    # Merge affected files safely, keeping direct precedence over indirect
    affected_by_path: dict[str, dict[str, Any]] = {}
    for rec in all_impact_records:
        path = rec["affected_file_path"]
        existing = affected_by_path.get(path)
        if not existing or rec["distance"] < existing["distance"]:
            affected_by_path[path] = rec

    affected_records = sorted(
        affected_by_path.values(),
        key=lambda r: (r["distance"], r["affected_file_path"]),
    )

    old_stats = old_analysis["scan"]["stats"]
    new_stats = new_analysis["scan"]["stats"]

    return {
        "added_files": [f["relative_path"] for f in added_records],
        "deleted_files": [f["relative_path"] for f in deleted_records],
        "modified_files": [new_f["relative_path"] for _, new_f in modified_pairs],
        "changes": changes,
        "affected_records": affected_records,
        "direct_affected": [r["affected_file_path"] for r in affected_records if r["impact_level"] == "direct"],
        "indirect_affected": [r["affected_file_path"] for r in affected_records if r["impact_level"] == "indirect"],
        "old_summary": {
            "file_count": old_stats["file_count"],
            "total_loc": old_stats["total_loc"],
            "local_dependencies": len(old_analysis["local_dependencies"]),
            "circular_count": old_analysis["cycles"]["cycle_count"],
            "avg_risk_score": old_analysis["risk"]["avg_risk_score"],
        },
        "new_summary": {
            "file_count": new_stats["file_count"],
            "total_loc": new_stats["total_loc"],
            "local_dependencies": len(new_analysis["local_dependencies"]),
            "circular_count": new_analysis["cycles"]["cycle_count"],
            "avg_risk_score": new_analysis["risk"]["avg_risk_score"],
        },
        "stats": {
            "added_count": len(added_records),
            "deleted_count": len(deleted_records),
            "modified_count": len(modified_pairs),
            "total_changed": len(changes),
            "affected_count": len(affected_records),
        },
    }
