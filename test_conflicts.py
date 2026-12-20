
from datetime import date, timedelta

import conflicts


class FakeConnection:

    def __init__(self, tasks, dependencies, availability):
        self.tasks = tasks
        self.dependencies = dependencies
        self.availability = availability

    def execute(self, query, parameters=()):
        if "FROM tasks" in query:
            return FakeResult(self.tasks)

        if "FROM task_dependencies" in query:
            return FakeResult(self.dependencies)

        if "FROM availability" in query:
            return FakeResult(self.availability)

        return FakeResult([])

    def close(self):
        pass


class FakeResult:

    def __init__(self, rows):
        self.rows = rows

    def fetchall(self):
        return self.rows


def make_task(task_id, title, due_date, effort, status="Pending"):
    return {
        "id": task_id,
        "title": title,
        "due_date": str(due_date),
        "estimated_effort": effort,
        "status": status
    }


def run_detection(monkeypatch, tasks, dependencies=None, availability=None):
    fake_connection = FakeConnection(
        tasks,
        dependencies or [],
        availability or []
    )

    monkeypatch.setattr(
        conflicts,
        "get_connection",
        lambda: fake_connection
    )

    return conflicts.detect_planning_problems(1)


def test_detects_overloaded_day(monkeypatch):
    tomorrow = date.today() + timedelta(days=1)

    tasks = [
        make_task(1, "Assignment", tomorrow, 5)
    ]

    availability = [
        {
            "study_date": str(tomorrow),
            "available_hours": 2
        }
    ]

    problems = run_detection(
        monkeypatch, tasks, availability=availability
    )

    assert any(
        p["type"] == "Overloaded Day"
        for p in problems
    )


def test_detects_close_deadlines(monkeypatch):
    tomorrow = date.today() + timedelta(days=1)
    next_day = date.today() + timedelta(days=2)

    tasks = [
        make_task(1, "Quiz", tomorrow, 1),
        make_task(2, "Assignment", next_day, 2)
    ]

    problems = run_detection(monkeypatch, tasks)

    assert any(
        p["type"] == "Close Deadlines"
        for p in problems
    )


def test_detects_insufficient_preparation_time(monkeypatch):
    deadline = date.today() + timedelta(days=3)

    tasks = [
        make_task(1, "Project", deadline, 8)
    ]

    availability = [
        {
            "study_date": str(date.today() + timedelta(days=1)),
            "available_hours": 1
        },
        {
            "study_date": str(date.today() + timedelta(days=2)),
            "available_hours": 1
        }
    ]

    problems = run_detection(
        monkeypatch, tasks, availability=availability
    )

    assert any(
        p["type"] == "Insufficient Preparation Time"
        for p in problems
    )


def test_detects_dependency_deadline_conflict(monkeypatch):
    dependent_deadline = date.today() + timedelta(days=2)
    prerequisite_deadline = date.today() + timedelta(days=4)

    tasks = [
        make_task(1, "Final Project", dependent_deadline, 3),
        make_task(2, "Research", prerequisite_deadline, 2)
    ]

    dependencies = [
        {
            "task_id": 1,
            "prerequisite_task_id": 2
        }
    ]

    problems = run_detection(
        monkeypatch,
        tasks,
        dependencies=dependencies
    )

    assert any(
        p["type"] == "Dependency Deadline Conflict"
        for p in problems
    )


def test_completed_tasks_are_not_reported(monkeypatch):
    tasks = [
        make_task(
            1,
            "Completed Assignment",
            date.today(),
            5,
            "Completed"
        )
    ]

    problems = run_detection(monkeypatch, tasks)

    assert problems == []


def test_no_problems_when_no_tasks_exist(monkeypatch):
    problems = run_detection(monkeypatch, [])

    assert problems == []
