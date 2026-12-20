
from datetime import date, timedelta

from database import get_connection
from scheduling import generate_schedule


def test_schedule_never_exceeds_daily_capacity():
    user_id = 1
    start = date.today()

    result = generate_schedule(user_id, start, 7)

    connection = get_connection()
    try:
        availability = connection.execute(
            """
            SELECT study_date, available_hours
            FROM availability
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchall()
    finally:
        connection.close()

    capacities = {
        item["study_date"]: float(item["available_hours"])
        for item in availability
    }

    daily_totals = {}

    for item in result["schedule"]:
        day = item["date"]
        daily_totals[day] = (
            daily_totals.get(day, 0) + item["hours"]
        )

    for day, hours in daily_totals.items():
        assert hours <= capacities.get(day, 0) + 0.01


def test_schedule_contains_required_fields():
    result = generate_schedule(1, date.today(), 7)

    for item in result["schedule"]:
        assert "date" in item
        assert "task" in item
        assert "hours" in item
        assert "priority" in item
        assert "due_date" in item
        assert item["hours"] > 0


def test_schedule_does_not_exceed_requested_period():
    start = date.today()
    end = start + timedelta(days=6)

    result = generate_schedule(1, start, 7)

    for item in result["schedule"]:
        scheduled_date = date.fromisoformat(item["date"])
        assert start <= scheduled_date <= end


def test_schedule_rejects_invalid_period():
    try:
        generate_schedule(1, date.today(), 0)
        assert False, "Expected ValueError"
    except ValueError:
        assert True
