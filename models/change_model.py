"""Version change diff persistence model."""

from typing import Any, Optional

from database.db import query_all, transaction
from utils.helpers import safe_json_dumps, safe_json_loads, utc_now_str


class ChangeModel:
    """Data-access layer for file-level and AST-level changes between two versions."""

    @staticmethod
    def save_changes(
        analysis_id: Optional[int],
        base_project_id: int,
        target_project_id: int,
        changes: list[dict[str, Any]],
        db_path: Optional[str] = None,
    ) -> None:
        now = utc_now_str()
        with transaction(db_path) as conn:
            for item in changes:
                conn.execute(
                    """
                    INSERT INTO changes (
                        analysis_id, base_project_id, target_project_id, file_path,
                        change_type, added_lines, deleted_lines, diff_summary,
                        diff_patch, function_diff_json, import_diff_json, created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        analysis_id,
                        base_project_id,
                        target_project_id,
                        item["file_path"],
                        item["change_type"],
                        item.get("added_lines", 0),
                        item.get("deleted_lines", 0),
                        item.get("diff_summary", ""),
                        item.get("diff_patch", ""),
                        safe_json_dumps(item.get("function_diff", {})),
                        safe_json_dumps(item.get("import_diff", {})),
                        now,
                    ),
                )

    @staticmethod
    def list_by_pair(base_project_id: int, target_project_id: int, db_path: Optional[str] = None) -> list[dict[str, Any]]:
        rows = query_all(
            """
            SELECT * FROM changes
            WHERE base_project_id = ? AND target_project_id = ?
            ORDER BY id DESC
            """,
            (base_project_id, target_project_id),
            db_path=db_path,
        )
        for row in rows:
            row["function_diff"] = safe_json_loads(row.get("function_diff_json"), {})
            row["import_diff"] = safe_json_loads(row.get("import_diff_json"), {})
        return rows

    @staticmethod
    def list_by_analysis(analysis_id: int, db_path: Optional[str] = None) -> list[dict[str, Any]]:
        rows = query_all(
            "SELECT * FROM changes WHERE analysis_id = ? ORDER BY file_path ASC",
            (analysis_id,),
            db_path=db_path,
        )
        for row in rows:
            row["function_diff"] = safe_json_loads(row.get("function_diff_json"), {})
            row["import_diff"] = safe_json_loads(row.get("import_diff_json"), {})
        return rows
