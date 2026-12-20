
from datetime import date, timedelta

from database import get_connection
from priority import calculate_priority


def generate_schedule(user_id, start_date, number_of_days=7):
    """
    Generate a study schedule using:
    1. Task deadlines
    2. Calculated task priority
    3. Remaining estimated effort
    4. Task dependencies
    5. Daily available study hours

    Heuristic:
    - Completed tasks are excluded.
    - Prerequisites are scheduled before dependent tasks.
    - Among tasks ready to schedule, higher priority comes first.
    - Earlier deadlines are considered when priorities are equal.
    - Tasks are allocated across available days without exceeding capacity.
    - No allocation is made after a task's deadline.
    - Unscheduled tasks are reported.
    """

    start = date.fromisoformat(str(start_date))

    if number_of_days <= 0:
        raise ValueError("Number of days must be positive.")

    end = start + timedelta(days=number_of_days - 1)

    connection = get_connection()

    try:
        tasks = connection.execute(
            """
            SELECT *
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

    # Daily capacity
    daily_capacity = {
        date.fromisoformat(item["study_date"]):
        float(item["available_hours"])
        for item in availability
    }

    daily_used = {
        start + timedelta(days=day): 0.0
        for day in range(number_of_days)
    }

    # Task lookup and dependency information
    task_lookup = {
        task["id"]: task
        for task in tasks
    }

    task_status = {
        task["id"]: task["status"]
        for task in tasks
    }

    prerequisite_map = {}

    for dependency in dependencies:
        task_id = dependency["task_id"]
        prerequisite_id = dependency["prerequisite_task_id"]

        prerequisite_map.setdefault(task_id, []).append(
            prerequisite_id
        )

    # Prepare pending tasks
    pending = {}

    for task in tasks:

        if task["status"] == "Completed":
            continue

        due_date = date.fromisoformat(task["due_date"])
        effort = float(task["estimated_effort"])

        priority = calculate_priority(
            task["due_date"],
            task["importance"],
            effort
        )

        pending[task["id"]] = {
            "id": task["id"],
            "title": task["title"],
            "due_date": due_date,
            "hours": effort,
            "priority": priority
        }

    schedule = []
    unscheduled_tasks = []

    # Track when each task's scheduled work finishes.
    completion_dates = {}

    # Tasks with no remaining effort need no study allocation.
    for task_id, task in list(pending.items()):
        if task["hours"] == 0:
            completion_dates[task_id] = start
            del pending[task_id]

    # Schedule tasks in dependency order.
    while pending:

        ready_tasks = []

        for task_id, task in pending.items():

            prerequisites = prerequisite_map.get(task_id, [])

            # A task is ready only when all prerequisites
            # are completed or fully scheduled.
            prerequisites_ready = all(
                task_status.get(prerequisite_id) == "Completed"
                or prerequisite_id in completion_dates
                for prerequisite_id in prerequisites
            )

            if prerequisites_ready:
                ready_tasks.append(task)

        # No ready task means a dependency cannot be resolved.
        if not ready_tasks:
            break

        # Priority first; earlier deadline breaks ties.
        ready_tasks.sort(
            key=lambda task: (
                -task["priority"],
                task["due_date"]
            )
        )

        task = ready_tasks[0]
        task_id = task["id"]

        prerequisites = prerequisite_map.get(task_id, [])

        # A dependent task can start only after its
        # latest prerequisite has been scheduled.
        prerequisite_dates = [
            completion_dates[prerequisite_id]
            for prerequisite_id in prerequisites
            if prerequisite_id in completion_dates
        ]

        earliest_date = start

        if prerequisite_dates:
            earliest_date = max(
                earliest_date,
                max(prerequisite_dates) + timedelta(days=1)
            )

        hours_remaining = task["hours"]
        task_last_date = None

        # Never schedule after the task deadline.
        last_allowed_date = min(task["due_date"], end)

        current_date = earliest_date

        while current_date <= last_allowed_date:

            capacity = daily_capacity.get(current_date, 0.0)
            used = daily_used.get(current_date, 0.0)

            free_hours = max(0.0, capacity - used)

            if free_hours > 0 and hours_remaining > 0:

                allocation = min(
                    hours_remaining,
                    free_hours
                )

                allocation = round(allocation, 2)

                if allocation > 0:

                    schedule.append({
                        "date": current_date.isoformat(),
                        "task": task["title"],
                        "hours": allocation,
                        "priority": task["priority"],
                        "due_date": task["due_date"].isoformat()
                    })

                    daily_used[current_date] += allocation

                    hours_remaining = round(
                        hours_remaining - allocation,
                        2
                    )

                    task_last_date = current_date

            current_date += timedelta(days=1)

        if hours_remaining <= 0:

            # This task is fully scheduled.
            completion_dates[task_id] = task_last_date
            del pending[task_id]

        else:

            # It cannot be completed within its deadline
            # and available capacity.
            unscheduled_tasks.append(
                f"{task['title']} "
                f"({hours_remaining:.2f} hours remaining)"
            )

            del pending[task_id]

    # Report tasks blocked by unresolved prerequisites.
    for task in pending.values():

        unscheduled_tasks.append(
            f"{task['title']} "
            "(prerequisite task could not be scheduled)"
        )

    # Sort displayed schedule by date.
    schedule.sort(
        key=lambda item: (
            item["date"],
            -item["priority"]
        )
    )

    return {
        "schedule": schedule,
        "unscheduled_tasks": unscheduled_tasks
    }
