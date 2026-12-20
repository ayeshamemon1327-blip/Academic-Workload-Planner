
from datetime import date, timedelta

import pytest

import database
from database import get_connection
from scheduling import generate_schedule


@pytest.fixture
def setup_scheduling_database(tmp_path, monkeypatch):
    # Use a separate temporary database for every test.
    test_db = tmp_path / "test_scheduling.db"
    monkeypatch.setattr(database, "DATABASE_PATH", test_db)

    # Create all database tables.
    database.initialize_database()

    connection = get_connection()

    try:
        # Create test user.
        connection.execute(
            """
            INSERT INTO users (username, email, password_hash)
            VALUES (?, ?, ?)
            """,
            ("schedule_test", "schedule@test.com", "test_hash")
        )

        user_id = connection.execute(
            "SELECT id FROM users WHERE username = ?",
            ("schedule_test",)
        ).fetchone()["id"]

        # Create test course.
        connection.execute(
            """
            INSERT INTO courses (user_id, course_name, course_code)
            VALUES (?, ?, ?)
            """,
            (user_id, "Test Course", "TEST101")
        )

        course_id = connection.execute(
            "SELECT id FROM courses WHERE user_id = ?",
            (user_id,)
        ).fetchone()["id"]

        # Create a test task.
        connection.execute(
            """
            INSERT INTO tasks (
                user_id, course_id, title, due_date,
                importance, estimated_effort, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                course_id,
                "Test Assignment",
                str(date.today() + timedelta(days=5)),
                5,
                2.0,
                "Pending"
            )
        )

        # Set daily availability for seven days.
        for day in range(7):
            study_date = date.today() + timedelta(days=day)

            connection.execute(
                """
                INSERT INTO availability (
                    user_id, study_date, available_hours
                )
                VALUES (?, ?, ?)
                """,
                (user_id, str(study_date), 3.0)
            )

        connection.commit()

    finally:
        connection.close()

    return user_id


def test_schedule_never_exceeds_daily_capacity(setup_scheduling_database):
    user_id = setup_scheduling_database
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


def test_schedule_contains_required_fields(setup_scheduling_database):
    user_id = setup_scheduling_database

    result = generate_schedule(user_id, date.today(), 7)

    for item in result["schedule"]:
        assert "date" in item
        assert "task" in item
        assert "hours" in item
        assert "priority" in item
        assert "due_date" in item
        assert item["hours"] > 0


def test_schedule_does_not_exceed_requested_period(setup_scheduling_database):
    user_id = setup_scheduling_database

    start = date.today()
    end = start + timedelta(days=6)

    result = generate_schedule(user_id, start, 7)

    for item in result["schedule"]:
        scheduled_date = date.fromisoformat(item["date"])
        assert start <= scheduled_date <= end


def test_schedule_rejects_invalid_period(setup_scheduling_database):
    user_id = setup_scheduling_database

    with pytest.raises(ValueError):
        generate_schedule(user_id, date.today(), 0)
