"""
Simple gamification helpers.

Badges (based on total number of COMPLETED courses for an employee):
    Beginner -> 1+ course completed
    Learner  -> 3+ courses completed
    Expert   -> 5+ courses completed

Only the highest earned badge is shown.
"""

BADGE_ICONS = {
    "Beginner": "🥉",
    "Learner": "🥈",
    "Expert": "🥇",
}

# Ordered from highest to lowest so we can return the first match.
BADGE_ORDER = [("Expert", 5), ("Learner", 3), ("Beginner", 1)]


def get_completed_course_count(employee_id):
    from models.assignment import Assignment
    return Assignment.query.filter_by(employee_id=employee_id, status="completed").count()


def get_current_badge(employee_id):
    """Returns (badge_name, icon) for the highest badge earned, or (None, None)."""
    completed = get_completed_course_count(employee_id)
    for name, threshold in BADGE_ORDER:
        if completed >= threshold:
            return name, BADGE_ICONS[name]
    return None, None


def get_next_badge(employee_id):
    """Returns (badge_name, courses_needed) for the next badge to unlock, or None if all earned."""
    completed = get_completed_course_count(employee_id)
    for name, threshold in reversed(BADGE_ORDER):  # ascending: Beginner, Learner, Expert
        if completed < threshold:
            return name, threshold - completed
    return None
