"""SQLite database connection and schema initialization utilities."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator, Optional

from flask import current_app, g, has_app_context

SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


def _resolve_db_path(db_path: Optional[Path | str] = None) -> Path:
    if db_path is not None:
        return Path(db_path)
    if has_app_context():
        return Path(current_app.config["DATABASE_PATH"])
    from config import Config

    return Path(Config.DATABASE_PATH)


def get_connection(db_path: Optional[Path | str] = None) -> sqlite3.Connection:
    """Create a configured SQLite connection with foreign keys and Row factory."""
    resolved = _resolve_db_path(db_path)
    resolved.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(resolved), detect_types=sqlite3.PARSE_DECLTYPES)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def get_db() -> sqlite3.Connection:
    """Return a request-scoped database connection inside Flask, or a fresh connection."""
    if has_app_context():
        if "db_conn" not in g:
            g.db_conn = get_connection()
        return g.db_conn
    return get_connection()


def close_db(exception: Optional[BaseException] = None) -> None:
    """Close the request-scoped SQLite connection at teardown."""
    conn = g.pop("db_conn", None)
    if conn is not None:
        conn.close()


@contextmanager
def transaction(db_path: Optional[Path | str] = None) -> Iterator[sqlite3.Connection]:
    """Context manager for safe SQLite transactions."""
    if db_path is None and has_app_context():
        conn = get_db()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
    else:
        conn = get_connection(db_path)
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()


def init_db(db_path: Optional[Path | str] = None) -> Path:
    """Initialize all SQLite tables from schema.sql."""
    resolved = _resolve_db_path(db_path)
    resolved.parent.mkdir(parents=True, exist_ok=True)
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    conn = get_connection(resolved)
    try:
        conn.executescript(schema_sql)
        conn.commit()
    finally:
        conn.close()
    return resolved


def init_app(app) -> None:
    """Register DB teardown and ensure runtime directories + schema exist."""
    for folder_key in ("INSTANCE_DIR", "UPLOAD_FOLDER", "EXTRACTED_FOLDER", "REPORTS_FOLDER"):
        folder = app.config.get(folder_key)
        if folder:
            Path(folder).mkdir(parents=True, exist_ok=True)
    init_db(app.config["DATABASE_PATH"])
    app.teardown_appcontext(close_db)


def row_to_dict(row: Optional[sqlite3.Row]) -> Optional[dict[str, Any]]:
    """Convert sqlite3.Row to a plain dict."""
    if row is None:
        return None
    return dict(row)


def query_all(sql: str, params: tuple[Any, ...] = (), db_path: Optional[Path | str] = None) -> list[dict[str, Any]]:
    """Execute a SELECT statement and return a list of dictionaries."""
    if db_path is None and has_app_context():
        cur = get_db().execute(sql, params)
        return [dict(r) for r in cur.fetchall()]
    conn = get_connection(db_path)
    try:
        cur = conn.execute(sql, params)
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


def query_one(sql: str, params: tuple[Any, ...] = (), db_path: Optional[Path | str] = None) -> Optional[dict[str, Any]]:
    """Execute a SELECT statement and return a single dictionary or None."""
    if db_path is None and has_app_context():
        cur = get_db().execute(sql, params)
        row = cur.fetchone()
        return dict(row) if row else None
    conn = get_connection(db_path)
    try:
        cur = conn.execute(sql, params)
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def execute_insert(sql: str, params: tuple[Any, ...] = (), db_path: Optional[Path | str] = None) -> int:
    """Execute an INSERT statement inside a transaction and return lastrowid."""
    with transaction(db_path) as conn:
        cur = conn.execute(sql, params)
        return int(cur.lastrowid)
