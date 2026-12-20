
from datetime import date, datetime
from database import get_connection


def normalize_date(value):
    """Convert date values into SQLite-compatible ISO strings."""

    if isinstance(value, datetime):
        return value.date().isoformat()

    if isinstance(value, date):
        return value.isoformat()

    return str(value)


# ---------------- COURSES ----------------

def add_course(user_id, course_name, course_code):
    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO courses (user_id, course_name, course_code)
            VALUES (?, ?, ?)
            """,
            (user_id, course_name.strip(), course_code.strip())
        )

        connection.commit()
        return True, "Course added successfully."

    except Exception:
        connection.rollback()
        return False, "Course code already exists or invalid data."

    finally:
        connection.close()


def get_courses(user_id):
    connection = get_connection()

    try:
        return connection.execute(
            """
            SELECT * FROM courses
            WHERE user_id = ?
            ORDER BY course_name
            """,
            (user_id,)
        ).fetchall()

    finally:
        connection.close()


def update_course(user_id, course_id, course_name, course_code):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE courses
            SET course_name = ?, course_code = ?
            WHERE id = ? AND user_id = ?
            """,
            (course_name.strip(), course_code.strip(), course_id, user_id)
        )

        connection.commit()
        return cursor.rowcount > 0

    except Exception:
        connection.rollback()
        return False

    finally:
        connection.close()


def delete_course(user_id, course_id):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            DELETE FROM courses
            WHERE id = ? AND user_id = ?
            """,
            (course_id, user_id)
        )

        connection.commit()
        return cursor.rowcount > 0

    finally:
        connection.close()


# ---------------- TASKS ----------------

def add_task(
    user_id,
    course_id,
    title,
    due_date,
    importance,
    estimated_effort,
    status="Pending"
):
    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO tasks
            (user_id, course_id, title, due_date,
             importance, estimated_effort, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                course_id,
                title.strip(),
                normalize_date(due_date),
                importance,
                estimated_effort,
                status
            )
        )

        connection.commit()
        return True, "Task added successfully."

    except Exception:
        connection.rollback()
        return False, "Invalid task information."

    finally:
        connection.close()


def get_tasks(user_id):
    connection = get_connection()

    try:
        return connection.execute(
            """
            SELECT tasks.*, courses.course_name, courses.course_code
            FROM tasks
            JOIN courses
                ON tasks.course_id = courses.id
                AND tasks.user_id = courses.user_id
            WHERE tasks.user_id = ?
            ORDER BY tasks.due_date
            """,
            (user_id,)
        ).fetchall()

    finally:
        connection.close()


def update_task(
    user_id,
    task_id,
    title,
    due_date,
    importance,
    estimated_effort,
    status
):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE tasks
            SET title = ?,
                due_date = ?,
                importance = ?,
                estimated_effort = ?,
                status = ?
            WHERE id = ? AND user_id = ?
            """,
            (
                title.strip(),
                normalize_date(due_date),
                importance,
                estimated_effort,
                status,
                task_id,
                user_id
            )
        )

        connection.commit()
        return cursor.rowcount > 0

    except Exception:
        connection.rollback()
        return False

    finally:
        connection.close()


def delete_task(user_id, task_id):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            DELETE FROM tasks
            WHERE id = ? AND user_id = ?
            """,
            (task_id, user_id)
        )

        connection.commit()
        return cursor.rowcount > 0

    finally:
        connection.close()
