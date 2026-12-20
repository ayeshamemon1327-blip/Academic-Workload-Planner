
from datetime import date
from database import get_connection


def get_progress_analytics(user_id):

    connection = get_connection()

    try:
        tasks = connection.execute(
            """
            SELECT status, due_date, estimated_effort
            FROM tasks
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchall()

    finally:
        connection.close()

    total_tasks = len(tasks)

    completed = sum(
        1 for task in tasks
        if task["status"] == "Completed"
    )

    pending = sum(
        1 for task in tasks
        if task["status"] != "Completed"
    )

    today = date.today()

    overdue = sum(
        1 for task in tasks
        if task["status"] != "Completed"
        and date.fromisoformat(task["due_date"]) < today
    )

    remaining_workload = sum(
        task["estimated_effort"]
        for task in tasks
        if task["status"] != "Completed"
    )

    completion_percentage = (
        (completed / total_tasks) * 100
        if total_tasks > 0 else 0
    )

    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed,
        "pending_tasks": pending,
        "overdue_tasks": overdue,
        "remaining_workload": round(remaining_workload, 2),
        "completion_percentage": round(completion_percentage, 2)
    }
