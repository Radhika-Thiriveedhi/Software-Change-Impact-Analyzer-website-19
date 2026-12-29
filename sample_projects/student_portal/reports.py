"""Academic reporting generator consuming student and attendance modules."""

from attendance import get_low_attendance_alerts
from database import run_select
from student import get_student_profile


def build_term_summary(student_id: int) -> dict:
    """Compile student profile and exam marks into a summary payload."""
    profile = get_student_profile(student_id)
    grades = run_select("SELECT subject, score FROM grades WHERE student_id = ?", (student_id,))
    return {
        "profile": profile,
        "grades": grades,
        "alerts": get_low_attendance_alerts(),
    }
