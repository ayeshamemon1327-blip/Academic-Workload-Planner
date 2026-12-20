
from datetime import date, timedelta
from database import get_connection


def set_availability(user_id, study_date, available_hours):
    connection = get_connection()
    try:
        connection.execute(
            """
            INSERT INTO availability (user_id, study_date, available_hours)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, study_date)
            DO UPDATE SET available_hours = excluded.available_hours
            """,
            (user_id, str(study_date), available_hours)
        )
        connection.commit()
        return True
    finally:
        connection.close()


def calculate_daily_workload(user_id, study_date):
    connection = get_connection()

    tasks = connection.execute(
        """
        SELECT estimated_effort
        FROM tasks
        WHERE user_id = ?
        AND due_date = ?
        AND status != 'Completed'
        """,
        (user_id, str(study_date))
    ).fetchall()

    availability = connection.execute(
        """
        SELECT available_hours
        FROM availability
        WHERE user_id = ? AND study_date = ?
        """,
        (user_id, str(study_date))
    ).fetchone()

    connection.close()

    total_hours = sum(task["estimated_effort"] for task in tasks)
    available_hours = availability["available_hours"] if availability else 0

    return {
        "total_workload": round(total_hours, 2),
        "available_hours": round(available_hours, 2),
        "overloaded": total_hours > available_hours
    }


def calculate_weekly_workload(user_id, start_date):
    start = date.fromisoformat(str(start_date))
    results = []

    for day in range(7):
        current_date = start + timedelta(days=day)
        daily = calculate_daily_workload(user_id, current_date)

        results.append({
            "date": str(current_date),
            **daily
        })

    return results
