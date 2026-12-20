
import sqlite3
import pytest
import management
import database


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    db_path = tmp_path / "isolation_test.db"

    def get_test_connection():
        connection = sqlite3.connect(db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    monkeypatch.setattr(database, "DATABASE_PATH", db_path)
    monkeypatch.setattr(management, "get_connection", get_test_connection)

    database.initialize_database()

    connection = get_test_connection()

    connection.execute("""
        INSERT INTO users (username, email, password_hash)
        VALUES ('user_a', 'a@example.com', 'test_hash')
    """)

    connection.execute("""
        INSERT INTO users (username, email, password_hash)
        VALUES ('user_b', 'b@example.com', 'test_hash')
    """)

    connection.commit()

    user_a = connection.execute(
        "SELECT id FROM users WHERE username = 'user_a'"
    ).fetchone()["id"]

    user_b = connection.execute(
        "SELECT id FROM users WHERE username = 'user_b'"
    ).fetchone()["id"]

    connection.close()

    return get_test_connection, user_a, user_b


def test_users_only_see_their_own_courses(test_db):
    get_connection, user_a, user_b = test_db

    management.add_course(user_a, "Database Systems", "DBMS101")
    management.add_course(user_b, "Computer Networks", "NET101")

    courses_a = management.get_courses(user_a)
    courses_b = management.get_courses(user_b)

    assert len(courses_a) == 1
    assert len(courses_b) == 1

    assert courses_a[0]["course_name"] == "Database Systems"
    assert courses_b[0]["course_name"] == "Computer Networks"


def test_user_cannot_update_another_users_course(test_db):
    get_connection, user_a, user_b = test_db

    management.add_course(user_a, "Database Systems", "DBMS101")

    course_id = management.get_courses(user_a)[0]["id"]

    result = management.update_course(
        user_b,
        course_id,
        "Hacked Course",
        "HACK101"
    )

    assert result is False

    courses = management.get_courses(user_a)

    assert courses[0]["course_name"] == "Database Systems"


def test_user_cannot_delete_another_users_course(test_db):
    get_connection, user_a, user_b = test_db

    management.add_course(user_a, "Database Systems", "DBMS101")

    course_id = management.get_courses(user_a)[0]["id"]

    result = management.delete_course(user_b, course_id)

    assert result is False
    assert len(management.get_courses(user_a)) == 1


def test_user_cannot_create_task_in_another_users_course(test_db):
    get_connection, user_a, user_b = test_db

    management.add_course(user_a, "Database Systems", "DBMS101")

    course_id = management.get_courses(user_a)[0]["id"]

    success, message = management.add_task(
        user_b,
        course_id,
        "Unauthorized Task",
        "2026-12-25",
        5,
        2
    )

    assert success is False


def test_users_only_see_their_own_tasks(test_db):
    get_connection, user_a, user_b = test_db

    management.add_course(user_a, "Database Systems", "DBMS101")
    management.add_course(user_b, "Computer Networks", "NET101")

    course_a = management.get_courses(user_a)[0]["id"]
    course_b = management.get_courses(user_b)[0]["id"]

    management.add_task(
        user_a, course_a, "Database Assignment",
        "2026-12-25", 5, 2
    )

    management.add_task(
        user_b, course_b, "Networking Assignment",
        "2026-12-26", 4, 3
    )

    tasks_a = management.get_tasks(user_a)
    tasks_b = management.get_tasks(user_b)

    assert len(tasks_a) == 1
    assert len(tasks_b) == 1

    assert tasks_a[0]["title"] == "Database Assignment"
    assert tasks_b[0]["title"] == "Networking Assignment"


def test_user_cannot_update_another_users_task(test_db):
    get_connection, user_a, user_b = test_db

    management.add_course(user_a, "Database Systems", "DBMS101")

    course_id = management.get_courses(user_a)[0]["id"]

    management.add_task(
        user_a, course_id, "Database Assignment",
        "2026-12-25", 5, 2
    )

    task_id = management.get_tasks(user_a)[0]["id"]

    result = management.update_task(
        user_b,
        task_id,
        "Unauthorized Update",
        "2026-12-26",
        4,
        3,
        "Pending"
    )

    assert result is False

    tasks = management.get_tasks(user_a)

    assert tasks[0]["title"] == "Database Assignment"


def test_user_cannot_delete_another_users_task(test_db):
    get_connection, user_a, user_b = test_db

    management.add_course(user_a, "Database Systems", "DBMS101")

    course_id = management.get_courses(user_a)[0]["id"]

    management.add_task(
        user_a, course_id, "Database Assignment",
        "2026-12-25", 5, 2
    )

    task_id = management.get_tasks(user_a)[0]["id"]

    result = management.delete_task(user_b, task_id)

    assert result is False
    assert len(management.get_tasks(user_a)) == 1
