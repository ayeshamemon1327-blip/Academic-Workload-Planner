
from datetime import date, timedelta
from database import get_connection


def detect_planning_problems(user_id):
    connection = get_connection()

    try:
        # Get all tasks belonging to this user.
        all_tasks = connection.execute(
            """
            SELECT id, title, due_date, estimated_effort, status
            FROM tasks
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchall()

        dependencies = connection.execute(
            """
            SELECT task_id, prerequisite_task_id
            FROM task_dependencies
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchall()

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

    today = date.today()

    pending_tasks = [
        task for task in all_tasks
        if task["status"] != "Completed"
    ]

    task_lookup = {
        task["id"]: task for task in all_tasks
    }

    available_hours = {
        date.fromisoformat(item["study_date"]):
        float(item["available_hours"])
        for item in availability
    }

    problems = []

    # --------------------------------------------------
    # 1. Detect overloaded days
    # --------------------------------------------------

    daily_workload = {}

    for task in pending_tasks:
        due_date = date.fromisoformat(task["due_date"])

        daily_workload[due_date] = (
            daily_workload.get(due_date, 0)
            + float(task["estimated_effort"])
        )

    for due_date, workload in daily_workload.items():

        capacity = available_hours.get(due_date, 0)

        if workload > capacity:
            problems.append({
                "type": "Overloaded Day",
                "date": due_date.isoformat(),
                "message": (
                    f"{workload:.2f} hours of tasks are due, "
                    f"but only {capacity:.2f} hours are available."
                )
            })

    # --------------------------------------------------
    # 2. Detect tasks with close deadlines
    # --------------------------------------------------

    for index, task in enumerate(pending_tasks):

        first_date = date.fromisoformat(task["due_date"])

        for other_task in pending_tasks[index + 1:]:

            second_date = date.fromisoformat(
                other_task["due_date"]
            )

            difference = abs((first_date - second_date).days)

            if difference <= 2:
                problems.append({
                    "type": "Close Deadlines",
                    "date": first_date.isoformat(),
                    "message": (
                        f"'{task['title']}' and "
                        f"'{other_task['title']}' have deadlines "
                        f"within two days."
                    )
                })

    # --------------------------------------------------
    # 3. Detect insufficient remaining preparation time
    # --------------------------------------------------

    upcoming_deadlines = sorted({
        date.fromisoformat(task["due_date"])
        for task in pending_tasks
        if date.fromisoformat(task["due_date"]) >= today
    })

    for deadline in upcoming_deadlines:

        # Total pending work due on or before this deadline.
        required_hours = sum(
            float(task["estimated_effort"])
            for task in pending_tasks
            if date.fromisoformat(task["due_date"]) <= deadline
        )

        # Total available study hours from today to deadline.
        available_capacity = sum(
            hours
            for study_date, hours in available_hours.items()
            if today <= study_date <= deadline
        )

        if required_hours > available_capacity:

            tasks_due = [
                task["title"]
                for task in pending_tasks
                if date.fromisoformat(task["due_date"]) == deadline
            ]

            problems.append({
                "type": "Insufficient Preparation Time",
                "date": deadline.isoformat(),
                "message": (
                    f"Pending work due by {deadline.isoformat()} "
                    f"requires {required_hours:.2f} hours, "
                    f"but only {available_capacity:.2f} study "
                    f"hours are available. Tasks due on this date: "
                    f"{', '.join(tasks_due)}."
                )
            })

    # --------------------------------------------------
    # 4. Detect dependency deadline conflicts
    # --------------------------------------------------

    for dependency in dependencies:

        task = task_lookup.get(dependency["task_id"])

        prerequisite = task_lookup.get(
            dependency["prerequisite_task_id"]
        )

        if task is None or prerequisite is None:
            continue

        # Completed dependent tasks do not need warnings.
        if task["status"] == "Completed":
            continue

        # Completed prerequisites do not create conflicts.
        if prerequisite["status"] == "Completed":
            continue

        task_deadline = date.fromisoformat(task["due_date"])

        prerequisite_deadline = date.fromisoformat(
            prerequisite["due_date"]
        )

        if prerequisite_deadline > task_deadline:
            problems.append({
                "type": "Dependency Deadline Conflict",
                "date": task_deadline.isoformat(),
                "message": (
                    f"Prerequisite '{prerequisite['title']}' "
                    f"is due after dependent task '{task['title']}'."
                )
            })

    return problems
