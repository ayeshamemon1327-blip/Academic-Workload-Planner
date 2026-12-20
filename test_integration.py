
import sqlite3
import pytest
from pathlib import Path
from datetime import date, timedelta

import database
import auth
import management
import dependencies
import workload
import scheduling
import analytics


@pytest.fixture
def integration_db(tmp_path, monkeypatch):

    db_path = tmp_path / "integration_test.db"

    def get_test_connection():
        connection = sqlite3.connect(db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    monkeypatch.setattr(database, "DATABASE_PATH", db_path)

    # All modules use the same isolated test database.
    for module in [
        auth,
        management,
        dependencies,
        workload,
        scheduling,
        analytics
    ]:
        monkeypatch.setattr(
            module,
            "get_connection",
            get_test_connection
        )

    database.initialize_database()

    return get_test_connection


def test_complete_academic_planner_workflow(integration_db):

    # 1. Register user
    success, message = auth.register_user(
        "integration_user",
        "integration@example.com",
        "testpassword123"
    )

    assert success is True

    # 2. Login
    login = auth.login_user(
        "integration_user",
        "testpassword123"
    )

    assert login is not None

    user_id = login["user_id"]
    token = login["token"]

    # 3. Validate authentication token
    assert auth.validate_token(token) == user_id

    # 4. Create course
    success, message = management.add_course(
        user_id,
        "Database Systems",
        "DBMS301"
    )

    assert success is True

    courses = management.get_courses(user_id)

    assert len(courses) == 1

    course_id = courses[0]["id"]

    # 5. Create two tasks
    due_date = date.today() + timedelta(days=2)

    success, message = management.add_task(
        user_id,
        course_id,
        "Database Assignment",
        due_date,
        5,
        2,
        "Pending"
    )

    assert success is True

    first_task = management.get_tasks(user_id)[0]
    first_task_id = first_task["id"]

    success, message = management.add_task(
        user_id,
        course_id,
        "Database Project",
        due_date,
        4,
        3,
        "Pending"
    )

    assert success is True

    tasks = management.get_tasks(user_id)

    assert len(tasks) == 2

    second_task_id = next(
        task["id"]
        for task in tasks
        if task["title"] == "Database Project"
    )

    # 6. Add task dependency
    success, message = dependencies.add_dependency(
        user_id,
        second_task_id,
        first_task_id
    )

    assert success is True

    assert dependencies.can_complete_task(
        user_id,
        second_task_id
    ) is False

    # 7. Set daily availability
    today = date.today()

    assert workload.set_availability(
        user_id,
        today,
        4
    ) is True

    # 8. Check daily workload
    daily_result = workload.calculate_daily_workload(
        user_id,
        due_date
    )

    assert daily_result["total_workload"] == 5.0

    # 9. Generate schedule
    schedule_result = scheduling.generate_schedule(
        user_id,
        today,
        number_of_days=7
    )

    assert "schedule" in schedule_result
    assert "unscheduled_tasks" in schedule_result

    # The dependent task should not be scheduled yet.
    scheduled_titles = [
        item["task"]
        for item in schedule_result["schedule"]
    ]

    assert "Database Project" not in scheduled_titles

    # 10. Complete prerequisite task
    success, message = dependencies.complete_task(
        user_id,
        first_task_id
    )

    assert success is True

    # 11. Dependent task can now be completed
    assert dependencies.can_complete_task(
        user_id,
        second_task_id
    ) is True

    # 12. Check analytics
    result = analytics.get_progress_analytics(user_id)

    assert result["total_tasks"] == 2
    assert result["completed_tasks"] == 1
    assert result["pending_tasks"] == 1
    assert result["completion_percentage"] == 50.0
    assert result["remaining_workload"] == 3.0
