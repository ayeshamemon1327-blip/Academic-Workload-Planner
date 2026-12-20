
import sqlite3
import dependencies


def test_circular_dependency_is_rejected(tmp_path, monkeypatch):

    db_path = tmp_path / "test_dependencies.db"

    connection = sqlite3.connect(db_path)

    connection.execute("""
        CREATE TABLE tasks (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            status TEXT DEFAULT 'Pending'
        )
    """)

    connection.execute("""
        CREATE TABLE task_dependencies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            task_id INTEGER NOT NULL,
            prerequisite_task_id INTEGER NOT NULL,
            UNIQUE(user_id, task_id, prerequisite_task_id)
        )
    """)

    connection.executemany(
        "INSERT INTO tasks (id, user_id) VALUES (?, ?)",
        [(1, 1), (2, 1), (3, 1)]
    )

    connection.commit()
    connection.close()

    def get_test_connection():
        return sqlite3.connect(db_path)

    monkeypatch.setattr(
        dependencies,
        "get_connection",
        get_test_connection
    )

    # Task 2 depends on Task 1
    success, message = dependencies.add_dependency(1, 2, 1)
    assert success, message

    # Task 3 depends on Task 2
    success, message = dependencies.add_dependency(1, 3, 2)
    assert success, message

    # Task 1 depending on Task 3 would create a cycle
    success, message = dependencies.add_dependency(1, 1, 3)

    assert success is False
    assert "circular" in message.lower()


def test_self_dependency_is_rejected(tmp_path, monkeypatch):

    db_path = tmp_path / "test_self.db"
    connection = sqlite3.connect(db_path)

    connection.execute("""
        CREATE TABLE tasks (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            status TEXT DEFAULT 'Pending'
        )
    """)

    connection.execute("""
        CREATE TABLE task_dependencies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            task_id INTEGER NOT NULL,
            prerequisite_task_id INTEGER NOT NULL,
            UNIQUE(user_id, task_id, prerequisite_task_id)
        )
    """)

    connection.execute(
        "INSERT INTO tasks (id, user_id) VALUES (1, 1)"
    )

    connection.commit()
    connection.close()

    monkeypatch.setattr(
        dependencies,
        "get_connection",
        lambda: sqlite3.connect(db_path)
    )

    success, message = dependencies.add_dependency(1, 1, 1)

    assert success is False
    assert "itself" in message.lower()
