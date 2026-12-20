
import sqlite3
import pytest
from datetime import date, timedelta

import workload


@pytest.fixture
def test_database(tmp_path, monkeypatch):

    database_path = tmp_path / "test_workload.db"

    def get_test_connection():
        connection = sqlite3.connect(database_path)
        connection.row_factory = sqlite3.Row
        return connection

    monkeypatch.setattr(
        workload,
        "get_connection",
        get_test_connection
    )

    connection = get_test_connection()

    connection.executescript("""
        CREATE TABLE tasks (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            due_date TEXT,
            estimated_effort REAL,
            status TEXT
        );

        CREATE TABLE availability (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            study_date TEXT,
            available_hours REAL,
            UNIQUE(user_id, study_date)
        );
    """)

    connection.commit()
    connection.close()

    return get_test_connection


def test_daily_workload_and_overload(test_database):

    connection = test_database()

    connection.execute(
        """
        INSERT INTO tasks
        (user_id, due_date, estimated_effort, status)
        VALUES (1, '2026-12-25', 3, 'Pending')
        """
    )

    connection.commit()
    connection.close()

    workload.set_availability(1, '2026-12-25', 2)

    result = workload.calculate_daily_workload(
        1, '2026-12-25'
    )

    assert result["total_workload"] == 3
    assert result["available_hours"] == 2
    assert result["overloaded"] is True


def test_no_overload(test_database):

    workload.set_availability(1, '2026-12-25', 4)

    connection = test_database()

    connection.execute(
        """
        INSERT INTO tasks
        (user_id, due_date, estimated_effort, status)
        VALUES (1, '2026-12-25', 2, 'Pending')
        """
    )

    connection.commit()
    connection.close()

    result = workload.calculate_daily_workload(
        1, '2026-12-25'
    )

    assert result["total_workload"] == 2
    assert result["available_hours"] == 4
    assert result["overloaded"] is False


def test_completed_tasks_not_counted(test_database):

    connection = test_database()

    connection.execute(
        """
        INSERT INTO tasks
        (user_id, due_date, estimated_effort, status)
        VALUES (1, '2026-12-25', 3, 'Completed')
        """
    )

    connection.commit()
    connection.close()

    result = workload.calculate_daily_workload(
        1, '2026-12-25'
    )

    assert result["total_workload"] == 0


def test_weekly_workload_has_seven_days(test_database):

    start = date(2026, 12, 19)

    result = workload.calculate_weekly_workload(
        1, start
    )

    assert len(result) == 7

    assert result[0]["date"] == "2026-12-19"
    assert result[-1]["date"] == "2026-12-25"


def test_availability_can_be_updated(test_database):

    workload.set_availability(1, '2026-12-25', 2)
    workload.set_availability(1, '2026-12-25', 5)

    result = workload.calculate_daily_workload(
        1, '2026-12-25'
    )

    assert result["available_hours"] == 5
