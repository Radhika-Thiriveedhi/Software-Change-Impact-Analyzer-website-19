"""Dependency persistence model."""

from typing import Any, Optional

from database.db import query_all, query_one, transaction
from utils.helpers import safe_json_dumps, safe_json_loads


class DependencyModel:
    """Data-access layer for resolved and external Python import relationships."""

    @staticmethod
    def replace_project_dependencies(
        project_id: int,
        dependencies_data: list[dict[str, Any]],
        path_to_id: dict[str, int],
        analysis_id: Optional[int] = None,
        db_path: Optional[str] = None,
    ) -> None:
        with transaction(db_path) as conn:
            conn.execute("DELETE FROM dependencies WHERE project_id = ?", (project_id,))
            for dep in dependencies_data:
                src_path = dep["source_path"]
                src_id = path_to_id.get(src_path)
                if src_id is None:
                    continue
                tgt_path = dep.get("target_path", "")
                tgt_id = path_to_id.get(tgt_path) if tgt_path else None
                conn.execute(
                    """
                    INSERT INTO dependencies (
                        project_id, analysis_id, source_file_id, target_file_id,
                        source_path, target_path, target_module, import_type,
                        imported_names, line_number, scope_type,
                        is_local, is_resolved, is_stdlib, is_circular
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        project_id,
                        analysis_id,
                        src_id,
                        tgt_id,
                        src_path,
                        tgt_path,
                        dep["target_module"],
                        dep.get("import_type", "import"),
                        safe_json_dumps(dep.get("imported_names", [])),
                        dep.get("line_number", 1),
                        dep.get("scope_type", "module"),
                        1 if dep.get("is_local") else 0,
                        1 if dep.get("is_resolved") else 0,
                        1 if dep.get("is_stdlib") else 0,
                        1 if dep.get("is_circular") else 0,
                    ),
                )

    @staticmethod
    def list_by_project(project_id: int, local_only: bool = False, db_path: Optional[str] = None) -> list[dict[str, Any]]:
        clause = "AND is_local = 1" if local_only else ""
        rows = query_all(
            f"""
            SELECT * FROM dependencies
            WHERE project_id = ? {clause}
            ORDER BY source_path ASC, line_number ASC
            """,
            (project_id,),
            db_path=db_path,
        )
        for row in rows:
            row["imported_names"] = safe_json_loads(row.get("imported_names"), [])
        return rows

    @staticmethod
    def count_all_local(db_path: Optional[str] = None) -> int:
        row = query_one("SELECT COUNT(*) AS cnt FROM dependencies WHERE is_local = 1", db_path=db_path)
        return int(row["cnt"]) if row else 0
