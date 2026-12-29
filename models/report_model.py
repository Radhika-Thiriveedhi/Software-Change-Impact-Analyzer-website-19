"""Generated PDF and data report metadata persistence model."""

from typing import Any, Optional

from database.db import query_all, query_one, transaction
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
        now = utc_now_str()
        with transaction(db_path) as conn:
            cur = conn.execute(
                """
                INSERT INTO reports (project_id, analysis_id, title, report_type, file_path, file_size, summary_text, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (project_id, analysis_id, title, report_type, str(file_path), file_size, summary_text, now),
            )
            return int(cur.lastrowid)

    @staticmethod
    def list_all(project_id: Optional[int] = None, db_path: Optional[str] = None) -> list[dict[str, Any]]:
        if project_id is not None:
            return query_all(
                """
                SELECT r.*, p.name AS project_name, p.version_label
                FROM reports r
                JOIN projects p ON p.id = r.project_id
                WHERE r.project_id = ?
                ORDER BY r.id DESC
                """,
                (project_id,),
                db_path=db_path,
            )
        return query_all(
            """
            SELECT r.*, p.name AS project_name, p.version_label
            FROM reports r
            JOIN projects p ON p.id = r.project_id
            ORDER BY r.id DESC
            """,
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
