"""Project model for CRUD operations on the projects table."""

from typing import Any, Optional

from database.db import query_all, query_one, transaction
from utils.helpers import slugify, utc_now_str


class ProjectModel:
    """Data-access layer for scanned Python projects."""

    @staticmethod
    def create(
        name: str,
        root_path: str,
        description: str = "",
        version_label: str = "v1.0",
        source_type: str = "zip",
        db_path: Optional[str] = None,
    ) -> int:
        now = utc_now_str()
        slug = slugify(name)
        with transaction(db_path) as conn:
            cur = conn.execute(
                """
                INSERT INTO projects (name, slug, description, version_label, source_type, root_path, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (name.strip(), slug, description.strip(), version_label.strip(), source_type, str(root_path), now, now),
            )
            return int(cur.lastrowid)

    @staticmethod
    def get_by_id(project_id: int, db_path: Optional[str] = None) -> Optional[dict[str, Any]]:
        return query_one("SELECT * FROM projects WHERE id = ?", (project_id,), db_path=db_path)

    @staticmethod
    def list_all(db_path: Optional[str] = None) -> list[dict[str, Any]]:
        return query_all(
            """
            SELECT p.*,
                   (SELECT COUNT(*) FROM dependencies d WHERE d.project_id = p.id AND d.is_local = 1) AS local_dep_count,
                   (SELECT COUNT(*) FROM analyses a WHERE a.project_id = p.id) AS analysis_count,
                   (SELECT MAX(max_risk_score) FROM analyses a WHERE a.project_id = p.id) AS latest_max_risk
            FROM projects p
            ORDER BY p.updated_at DESC, p.id DESC
            """,
            db_path=db_path,
        )

    @staticmethod
    def update_scan_stats(
        project_id: int,
        file_count: int,
        total_loc: int,
        total_functions: int,
        total_classes: int,
        db_path: Optional[str] = None,
    ) -> None:
        now = utc_now_str()
        with transaction(db_path) as conn:
            conn.execute(
                """
                UPDATE projects
                SET file_count = ?, total_loc = ?, total_functions = ?, total_classes = ?,
                    last_scanned_at = ?, updated_at = ?
                WHERE id = ?
                """,
                (file_count, total_loc, total_functions, total_classes, now, now, project_id),
            )

    @staticmethod
    def delete(project_id: int, db_path: Optional[str] = None) -> bool:
        with transaction(db_path) as conn:
            cur = conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
            return cur.rowcount > 0

    @staticmethod
    def count_all(db_path: Optional[str] = None) -> int:
        row = query_one("SELECT COUNT(*) AS cnt FROM projects", db_path=db_path)
        return int(row["cnt"]) if row else 0
