"""Student Portal application entrypoint."""

from attendance import get_low_attendance_alerts
from reports import build_term_summary
from student import list_active_students


def run_portal_summary() -> dict:
    """Generate a snapshot summary across active students."""
    students = list_active_students()
    alerts = get_low_attendance_alerts()
    sample = build_term_summary(students[0]["id"]) if students else {}
    return {"student_count": len(students), "alerts": alerts, "sample": sample}
