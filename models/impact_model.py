"""Impact analysis result persistence model."""

from typing import Any, Optional

from database.db import query_all, transaction
from utils.helpers import safe_json_dumps, safe_json_loads, utc_now_str


class ImpactModel:
    """Data-access layer for change-impact propagation rows."""

    @staticmethod
    def save_results(
        project_id: int,
        analysis_id: Optional[int],
        target_file_path: str,
        impacts: list[dict[str, Any]],
        db_path: Optional[str] = None,
    ) -> None:
        now = utc_now_str()
        with transaction(db_path) as conn:
            for item in impacts:
                conn.execute(
                    """
                    INSERT INTO impact_results (
                        analysis_id, project_id, target_file_path, affected_file_path,
                        impact_level, distance, propagation_path, affected_functions,
                        confidence, reason, created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        analysis_id,
                        project_id,
                        target_file_path,
                        item["affected_file_path"],
                        item["impact_level"],
                        item.get("distance", 1),
                        safe_json_dumps(item.get("propagation_path", [])),
                        safe_json_dumps(item.get("affected_functions", [])),
                        item.get("confidence", "medium"),
                        item.get("reason", ""),
                        now,
                    ),
                )

    @staticmethod
    def list_by_project(project_id: int, limit: int = 100, db_path: Optional[str] = None) -> list[dict[str, Any]]:
        rows = query_all(
            """
            SELECT * FROM impact_results
            WHERE project_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (project_id, limit),
            db_path=db_path,
        )
        for row in rows:
            row["propagation_path"] = safe_json_loads(row.get("propagation_path"), [])
            row["affected_functions"] = safe_json_loads(row.get("affected_functions"), [])
        return rows
