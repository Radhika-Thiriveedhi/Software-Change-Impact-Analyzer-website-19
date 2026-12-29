"""Attendance tracking module (participates in circular import with student.py)."""

from database import run_select
from student import list_active_students


def compute_attendance_rate(student_id: int) -> float:
    """Compute attendance percentage from recorded sessions."""
    records = run_select("SELECT present FROM attendance WHERE student_id = ?", (student_id,))
    if not records:
        return 100.0
    present_count = sum(1 for r in records if r.get("present"))
    return round((present_count / len(records)) * 100.0, 1)


def get_low_attendance_alerts(threshold: float = 75.0) -> list[dict]:
    """Flag active students falling below the required attendance threshold."""
    alerts = []
    for stud in list_active_students():
        rate = compute_attendance_rate(stud["id"])
        if rate < threshold:
            alerts.append({"student": stud["name"], "rate": rate})
    return alerts
