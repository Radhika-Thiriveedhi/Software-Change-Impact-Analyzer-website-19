"""Database helper module for Student Portal."""

import sqlite3


def open_portal_db(db_file: str = "portal.db") -> sqlite3.Connection:
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    return conn


def run_select(query: str, params: tuple = ()) -> list[dict]:
    conn = open_portal_db()
    try:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()
