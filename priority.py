
from datetime import date


def calculate_priority(due_date, importance, estimated_effort):
    """
    Priority score: 0–100.
    Higher score means higher priority.
    """

    deadline = date.fromisoformat(str(due_date))
    days_left = (deadline - date.today()).days

    if days_left <= 0:
        urgency = 100
    elif days_left <= 2:
        urgency = 90
    elif days_left <= 7:
        urgency = 70
    elif days_left <= 14:
        urgency = 50
    else:
        urgency = 30

    importance_score = (importance / 5) * 100

    effort_score = min(estimated_effort * 10, 100)

    priority = (
        urgency * 0.5
        + importance_score * 0.3
        + effort_score * 0.2
    )

    return round(priority, 2)
