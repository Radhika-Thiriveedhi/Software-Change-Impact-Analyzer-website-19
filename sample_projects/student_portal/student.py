"""Student entity and profile lookup (demonstrates circular dependency with attendance)."""

from attendance import compute_attendance_rate
from database import run_select


def get_student_profile(student_id: int) -> dict:
    """Fetch student record enriched with attendance percentage."""
    rows = run_select("SELECT * FROM students WHERE id = ?", (student_id,))
    profile = rows[0] if rows else {"id": student_id, "name": "Unknown"}
    profile["attendance_pct"] = compute_attendance_rate(student_id)
    return profile


def list_active_students() -> list[dict]:
    """Return enrolled students."""
    return run_select("SELECT * FROM students WHERE active = 1")
