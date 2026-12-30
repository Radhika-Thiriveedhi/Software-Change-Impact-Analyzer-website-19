"""Generated PDF and data report metadata persistence model."""

from typing import Any, Optional

from database.db import execute_insert, query_all, query_one
from utils.helpers import utc_now_str


class ReportModel:
    """Data-access layer for generated PDF/CSV/JSON engineering reports."""

    @staticmethod
    def create(
        project_id: int,
        title: str,
        report_type: str,
        file_path: str,
        file_size: int = 0,
        summary_text: str = "",
        analysis_id: Optional[int] = None,
        db_path: Optional[str] = None,
    ) -> int:
        return execute_insert(
            """
            INSERT INTO reports (project_id, analysis_id, title, report_type, file_path, file_size, summary_text, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (project_id, analysis_id, title, report_type, str(file_path), file_size, summary_text, utc_now_str()),
            db_path=db_path,
        )

    @staticmethod
    def list_all(project_id: Optional[int] = None, db_path: Optional[str] = None) -> list[dict[str, Any]]:
        where_clause = "WHERE r.project_id = ?" if project_id is not None else ""
        params = (project_id,) if project_id is not None else ()
        return query_all(
            f"""
            SELECT r.*, p.name AS project_name, p.version_label
            FROM reports r
            JOIN projects p ON p.id = r.project_id
            {where_clause}
            ORDER BY r.id DESC
            """,
            params,
            db_path=db_path,
        )

    @staticmethod
    def get_by_id(report_id: int, db_path: Optional[str] = None) -> Optional[dict[str, Any]]:
        return query_one(
            """
            SELECT r.*, p.name AS project_name, p.version_label
            FROM reports r
            JOIN projects p ON p.id = r.project_id
            WHERE r.id = ?
            """,
            (report_id,),
            db_path=db_path,
        )

    @staticmethod
    def delete(report_id: int, db_path: Optional[str] = None) -> bool:
        with transaction(db_path) as conn:
            cur = conn.execute("DELETE FROM reports WHERE id = ?", (report_id,))
            return cur.rowcount > 0
