"""Code complexity analyzer aggregating module and function cyclomatic complexity."""

from typing import Any


def analyze_complexity(scanned_files: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute per-file and project-wide complexity metrics from AST scan output."""
    per_file: list[dict[str, Any]] = []
    all_fn_complexities: list[int] = []

    for file_info in scanned_files:
        rel_path = file_info["relative_path"]
        functions = file_info.get("functions", [])
        fn_complexities = [int(fn.get("complexity", 1)) for fn in functions]
        all_fn_complexities.extend(fn_complexities)

        total_fn_comp = sum(fn_complexities)
        max_fn_comp = max(fn_complexities) if fn_complexities else 1
        avg_fn_comp = round(total_fn_comp / len(fn_complexities), 2) if fn_complexities else 1.0
        module_comp = int(file_info.get("complexity_score", 1))
        code_lines = int(file_info.get("code_lines", 0))

        # Normalized 0..100 complexity pressure index
        pressure = min(100.0, round(module_comp * 2.2 + max_fn_comp * 4.5 + (code_lines / 40.0), 2))
        if pressure >= 70:
            rating = "Complex"
        elif pressure >= 40:
            rating = "Moderate"
        else:
            rating = "Clean"

        per_file.append(
            {
                "file_path": rel_path,
                "code_lines": code_lines,
                "function_count": len(functions),
                "module_complexity": module_comp,
                "max_function_complexity": max_fn_comp,
                "avg_function_complexity": avg_fn_comp,
                "complexity_pressure": pressure,
                "rating": rating,
            }
        )

    per_file.sort(key=lambda item: (-item["complexity_pressure"], item["file_path"]))
    return {
        "per_file": per_file,
        "by_path": {item["file_path"]: item for item in per_file},
        "avg_function_complexity": round(
            sum(all_fn_complexities) / len(all_fn_complexities), 2
        )
        if all_fn_complexities
        else 1.0,
        "max_function_complexity": max(all_fn_complexities) if all_fn_complexities else 1,
    }
