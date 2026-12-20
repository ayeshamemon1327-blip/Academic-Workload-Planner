
from database import get_connection


def creates_cycle(connection, user_id, task_id, prerequisite_task_id):
    """
    Check whether adding this dependency would create a cycle.
    A task cannot depend on itself or on one of its own dependents.
    """

    visited = set()
    stack = [prerequisite_task_id]

    while stack:
        current_task = stack.pop()

        if current_task == task_id:
            return True

        if current_task in visited:
            continue

        visited.add(current_task)

        rows = connection.execute(
            """
            SELECT prerequisite_task_id
            FROM task_dependencies
            WHERE user_id = ? AND task_id = ?
            """,
            (user_id, current_task)
        ).fetchall()

        for row in rows:
            stack.append(row[0])

    return False


def add_dependency(user_id, task_id, prerequisite_task_id):
    """Add a prerequisite relationship between two tasks."""

    if task_id == prerequisite_task_id:
        return False, "A task cannot depend on itself."

    connection = get_connection()

    try:
        task = connection.execute(
            """
            SELECT id
            FROM tasks
            WHERE id = ? AND user_id = ?
            """,
            (task_id, user_id)
        ).fetchone()

        prerequisite = connection.execute(
            """
            SELECT id
            FROM tasks
            WHERE id = ? AND user_id = ?
            """,
            (prerequisite_task_id, user_id)
        ).fetchone()

        if task is None or prerequisite is None:
            return False, "Task or prerequisite task not found."

        duplicate = connection.execute(
            """
            SELECT id
            FROM task_dependencies
            WHERE user_id = ?
              AND task_id = ?
              AND prerequisite_task_id = ?
            """,
            (user_id, task_id, prerequisite_task_id)
        ).fetchone()

        if duplicate:
            return False, "This dependency already exists."

        if creates_cycle(
            connection,
            user_id,
            task_id,
            prerequisite_task_id
        ):
            return False, "Circular dependency is not allowed."

        connection.execute(
            """
            INSERT INTO task_dependencies
            (user_id, task_id, prerequisite_task_id)
            VALUES (?, ?, ?)
            """,
            (user_id, task_id, prerequisite_task_id)
        )

        connection.commit()
        return True, "Dependency added successfully."

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()


def can_complete_task(user_id, task_id):
    """Check whether all prerequisite tasks are completed."""

    connection = get_connection()

    try:
        task = connection.execute(
            """
            SELECT id
            FROM tasks
            WHERE id = ? AND user_id = ?
            """,
            (task_id, user_id)
        ).fetchone()

        if task is None:
            return False

        incomplete = connection.execute(
            """
            SELECT COUNT(*)
            FROM task_dependencies d
            JOIN tasks t
              ON t.id = d.prerequisite_task_id
             AND t.user_id = d.user_id
            WHERE d.user_id = ?
              AND d.task_id = ?
              AND t.status != 'Completed'
            """,
            (user_id, task_id)
        ).fetchone()[0]

        return incomplete == 0

    finally:
        connection.close()


def complete_task(user_id, task_id):
    """Complete a task only when all prerequisites are completed."""

    connection = get_connection()

    try:
        task = connection.execute(
            """
            SELECT id
            FROM tasks
            WHERE id = ? AND user_id = ?
            """,
            (task_id, user_id)
        ).fetchone()

        if task is None:
            return False, "Task not found."

        incomplete = connection.execute(
            """
            SELECT COUNT(*)
            FROM task_dependencies d
            JOIN tasks t
              ON t.id = d.prerequisite_task_id
             AND t.user_id = d.user_id
            WHERE d.user_id = ?
              AND d.task_id = ?
              AND t.status != 'Completed'
            """,
            (user_id, task_id)
        ).fetchone()[0]

        if incomplete > 0:
            return False, "Complete prerequisite tasks first."

        connection.execute(
            """
            UPDATE tasks
            SET status = 'Completed'
            WHERE id = ? AND user_id = ?
            """,
            (task_id, user_id)
        )

        connection.commit()
        return True, "Task completed successfully."

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()
