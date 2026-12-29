"""Analysis and risk result persistence models."""

from typing import Any, Optional

from database.db import query_all, query_one, transaction
from utils.helpers import safe_json_dumps, safe_json_loads, utc_now_str


class AnalysisModel:
    """Data-access layer for analysis runs and module risk findings."""

    @staticmethod
    def create(
        project_id: int,
        analysis_type: str = "full_scan",
        target_file: str = "",
        total_files: int = 0,
        total_dependencies: int = 0,
        local_dependencies: int = 0,
        external_dependencies: int = 0,
        total_functions: int = 0,
        total_classes: int = 0,
        circular_count: int = 0,
        high_risk_count: int = 0,
        avg_risk_score: float = 0.0,
        max_risk_score: float = 0.0,
        summary_data: Optional[dict[str, Any]] = None,
        db_path: Optional[str] = None,
    ) -> int:
        now = utc_now_str()
        with transaction(db_path) as conn:
            cur = conn.execute(
                """
                INSERT INTO analyses (
                    project_id, analysis_type, status, target_file,
                    total_files, total_dependencies, local_dependencies, external_dependencies,
                    total_functions, total_classes, circular_count, high_risk_count,
                    avg_risk_score, max_risk_score, summary_json, created_at
                )
                VALUES (?, ?, 'completed', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    project_id,
                    analysis_type,
                    target_file,
                    total_files,
                    total_dependencies,
                    local_dependencies,
                    external_dependencies,
                    total_functions,
                    total_classes,
                    circular_count,
                    high_risk_count,
                    round(float(avg_risk_score), 2),
                    round(float(max_risk_score), 2),
                    safe_json_dumps(summary_data or {}),
                    now,
                ),
            )
            return int(cur.lastrowid)

    @staticmethod
    def save_risk_results(
        project_id: int,
        analysis_id: int,
        risk_items: list[dict[str, Any]],
        db_path: Optional[str] = None,
    ) -> None:
        now = utc_now_str()
        with transaction(db_path) as conn:
            conn.execute("DELETE FROM risk_results WHERE project_id = ?", (project_id,))
            for item in risk_items:
                conn.execute(
                    """
                    INSERT INTO risk_results (
                        analysis_id, project_id, file_path, risk_score, risk_level,
                        fan_in, fan_out, complexity_score, cycle_involvement,
                        change_frequency, factors_json, created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        analysis_id,
                        project_id,
                        item["file_path"],
                        round(float(item["risk_score"]), 2),
                        item["risk_level"],
                        item.get("fan_in", 0),
                        item.get("fan_out", 0),
                        item.get("complexity_score", 1),
                        item.get("cycle_involvement", 0),
                        item.get("change_frequency", 0),
                        safe_json_dumps(item.get("factors", {})),
                        now,
                    ),
                )

    @staticmethod
    def list_risk_by_project(project_id: int, db_path: Optional[str] = None) -> list[dict[str, Any]]:
        rows = query_all(
            """
            SELECT * FROM risk_results
            WHERE project_id = ?
            ORDER BY risk_score DESC, file_path ASC
            """,
            (project_id,),
            db_path=db_path,
        )
        for row in rows:
            row["factors"] = safe_json_loads(row.get("factors_json"), {})
        return rows

    @staticmethod
    def list_history(project_id: Optional[int] = None, limit: int = 50, db_path: Optional[str] = None) -> list[dict[str, Any]]:
        if project_id is not None:
            rows = query_all(
                """
                SELECT a.*, p.name AS project_name, p.version_label
                FROM analyses a
                JOIN projects p ON p.id = a.project_id
                WHERE a.project_id = ?
                ORDER BY a.id DESC
                LIMIT ?
                """,
                (project_id, limit),
                db_path=db_path,
            )
        else:
            rows = query_all(
                """
                SELECT a.*, p.name AS project_name, p.version_label
                FROM analyses a
                JOIN projects p ON p.id = a.project_id
                ORDER BY a.id DESC
                LIMIT ?
                """,
                (limit,),
                db_path=db_path,
            )
        for row in rows:
            row["summary"] = safe_json_loads(row.get("summary_json"), {})
        return rows

    @staticmethod
    def get_by_id(analysis_id: int, db_path: Optional[str] = None) -> Optional[dict[str, Any]]:
        row = query_one(
            """
            SELECT a.*, p.name AS project_name, p.version_label
            FROM analyses a
            JOIN projects p ON p.id = a.project_id
            WHERE a.id = ?
            """,
            (analysis_id,),
            db_path=db_path,
        )
        if row:
            row["summary"] = safe_json_loads(row.get("summary_json"), {})
        return row

    @staticmethod
    def get_latest_for_project(project_id: int, db_path: Optional[str] = None) -> Optional[dict[str, Any]]:
        row = query_one(
            """
            SELECT * FROM analyses
            WHERE project_id = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (project_id,),
            db_path=db_path,
        )
        if row:
            row["summary"] = safe_json_loads(row.get("summary_json"), {})
        return row

    @staticmethod
    def count_high_risk_modules(db_path: Optional[str] = None) -> int:
        row = query_one(
            "SELECT COUNT(*) AS cnt FROM risk_results WHERE risk_level IN ('High', 'Critical')",
            db_path=db_path,
        )
        return int(row["cnt"]) if row else 0
