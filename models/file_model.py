"""File, function, and class persistence models."""

from typing import Any, Optional

from database.db import query_all, query_one, transaction
from utils.helpers import safe_json_dumps, safe_json_loads


class FileModel:
    """Data-access layer for scanned Python files and their AST symbols."""

    @staticmethod
    def replace_project_files(project_id: int, files_data: list[dict[str, Any]], db_path: Optional[str] = None) -> dict[str, int]:
        """Replace all file, function, and class records for a project and return path->file_id mapping."""
        path_to_id: dict[str, int] = {}
        with transaction(db_path) as conn:
            conn.execute("DELETE FROM functions WHERE project_id = ?", (project_id,))
            conn.execute("DELETE FROM classes WHERE project_id = ?", (project_id,))
            conn.execute("DELETE FROM dependencies WHERE project_id = ?", (project_id,))
            conn.execute("DELETE FROM project_files WHERE project_id = ?", (project_id,))

            for item in files_data:
                cur = conn.execute(
                    """
                    INSERT INTO project_files (
                        project_id, file_name, relative_path, module_name, package_name,
                        line_count, code_lines, comment_lines, blank_lines, file_size,
                        sha256_hash, syntax_valid, syntax_error, complexity_score
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        project_id,
                        item["file_name"],
                        item["relative_path"],
                        item["module_name"],
                        item.get("package_name", ""),
                        item.get("line_count", 0),
                        item.get("code_lines", 0),
                        item.get("comment_lines", 0),
                        item.get("blank_lines", 0),
                        item.get("file_size", 0),
                        item.get("sha256_hash", ""),
                        1 if item.get("syntax_valid", True) else 0,
                        item.get("syntax_error", ""),
                        item.get("complexity_score", 1),
                    ),
                )
                file_id = int(cur.lastrowid)
                path_to_id[item["relative_path"]] = file_id

                for fn in item.get("functions", []):
                    conn.execute(
                        """
                        INSERT INTO functions (
                            project_id, file_id, class_name, name, qualified_name,
                            line_start, line_end, parameters, calls, decorators,
                            complexity, is_method, is_async, docstring
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            project_id,
                            file_id,
                            fn.get("class_name", ""),
                            fn["name"],
                            fn.get("qualified_name", fn["name"]),
                            fn.get("line_start", 1),
                            fn.get("line_end", 1),
                            safe_json_dumps(fn.get("parameters", [])),
                            safe_json_dumps(fn.get("calls", [])),
                            safe_json_dumps(fn.get("decorators", [])),
                            fn.get("complexity", 1),
                            1 if fn.get("is_method") else 0,
                            1 if fn.get("is_async") else 0,
                            fn.get("docstring", ""),
                        ),
                    )

                for cls in item.get("classes", []):
                    conn.execute(
                        """
                        INSERT INTO classes (
                            project_id, file_id, name, base_classes, decorators,
                            line_start, line_end, method_count, docstring
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            project_id,
                            file_id,
                            cls["name"],
                            safe_json_dumps(cls.get("base_classes", [])),
                            safe_json_dumps(cls.get("decorators", [])),
                            cls.get("line_start", 1),
                            cls.get("line_end", 1),
                            cls.get("method_count", 0),
                            cls.get("docstring", ""),
                        ),
                    )
        return path_to_id

    @staticmethod
    def list_by_project(project_id: int, db_path: Optional[str] = None) -> list[dict[str, Any]]:
        return query_all(
            """
            SELECT pf.*,
                   (SELECT COUNT(*) FROM functions fn WHERE fn.file_id = pf.id) AS function_count,
                   (SELECT COUNT(*) FROM classes cl WHERE cl.file_id = pf.id) AS class_count,
                   (SELECT COUNT(*) FROM dependencies d WHERE d.source_file_id = pf.id AND d.is_local = 1) AS fan_out,
                   (SELECT COUNT(*) FROM dependencies d WHERE d.target_file_id = pf.id AND d.is_local = 1) AS fan_in
            FROM project_files pf
            WHERE pf.project_id = ?
            ORDER BY pf.relative_path ASC
            """,
            (project_id,),
            db_path=db_path,
        )

    @staticmethod
    def get_by_id(file_id: int, db_path: Optional[str] = None) -> Optional[dict[str, Any]]:
        return query_one("SELECT * FROM project_files WHERE id = ?", (file_id,), db_path=db_path)

    @staticmethod
    def get_by_path(project_id: int, relative_path: str, db_path: Optional[str] = None) -> Optional[dict[str, Any]]:
        return query_one(
            "SELECT * FROM project_files WHERE project_id = ? AND relative_path = ?",
            (project_id, relative_path),
            db_path=db_path,
        )

    @staticmethod
    def _list_symbols(
        table: str,
        alias: str,
        project_id: int,
        file_id: Optional[int],
        json_fields: tuple[str, ...],
        db_path: Optional[str] = None,
    ) -> list[dict[str, Any]]:
        extra = f"AND {alias}.file_id = ?" if file_id is not None else ""
        order = f"{alias}.line_start ASC" if file_id is not None else f"pf.relative_path ASC, {alias}.line_start ASC"
        params = (project_id, file_id) if file_id is not None else (project_id,)
        rows = query_all(
            f"""
            SELECT {alias}.*, pf.relative_path, pf.module_name
            FROM {table} {alias}
            JOIN project_files pf ON pf.id = {alias}.file_id
            WHERE {alias}.project_id = ? {extra}
            ORDER BY {order}
            """,
            params,
            db_path=db_path,
        )
        for row in rows:
            for field in json_fields:
                row[field] = safe_json_loads(row.get(field), [])
        return rows

    @staticmethod
    def list_functions(project_id: int, file_id: Optional[int] = None, db_path: Optional[str] = None) -> list[dict[str, Any]]:
        return FileModel._list_symbols("functions", "fn", project_id, file_id, ("parameters", "calls", "decorators"), db_path)

    @staticmethod
    def list_classes(project_id: int, file_id: Optional[int] = None, db_path: Optional[str] = None) -> list[dict[str, Any]]:
        return FileModel._list_symbols("classes", "cl", project_id, file_id, ("base_classes", "decorators"), db_path)

    @staticmethod
    def count_all(db_path: Optional[str] = None) -> int:
        row = query_one("SELECT COUNT(*) AS cnt FROM project_files", db_path=db_path)
        return int(row["cnt"]) if row else 0
