"""Database connection and parameterized query utilities for Ecommerce App."""

import sqlite3
from typing import Any


def get_connection(db_path: str = "ecommerce.db") -> sqlite3.Connection:
    """Open a SQLite database connection."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def execute_query(sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    """Execute a SQL statement and return row dicts."""
    conn = get_connection()
    try:
        cur = conn.execute(sql, params)
        conn.commit()
        return [dict(row) for row in cur.fetchall()]
    finally:
        conn.close()
