
import sqlite3
from pathlib import Path

# Database location
DATABASE_PATH = Path(__file__).parent / "academic_planner.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():

    connection = get_connection()
    cursor = connection.cursor()

    # USERS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # COURSES TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            course_name TEXT NOT NULL,
            course_code TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
                ON DELETE CASCADE,
            UNIQUE(id, user_id),
            UNIQUE(user_id, course_code)
        )
    """)

    # TASKS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            due_date TEXT NOT NULL,
            importance INTEGER NOT NULL CHECK(importance BETWEEN 1 AND 5),
            estimated_effort REAL NOT NULL CHECK(estimated_effort >= 0),
            status TEXT NOT NULL DEFAULT 'Pending'
                CHECK(status IN ('Pending', 'In Progress', 'Completed')),

            FOREIGN KEY (user_id) REFERENCES users(id)
                ON DELETE CASCADE,

            FOREIGN KEY (course_id, user_id)
                REFERENCES courses(id, user_id)
                ON DELETE CASCADE,

            UNIQUE(id, user_id)
        )
    """)

    # TASK DEPENDENCIES TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS task_dependencies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            task_id INTEGER NOT NULL,
            prerequisite_task_id INTEGER NOT NULL,

            CHECK(task_id != prerequisite_task_id),

            FOREIGN KEY (task_id, user_id)
                REFERENCES tasks(id, user_id)
                ON DELETE CASCADE,

            FOREIGN KEY (prerequisite_task_id, user_id)
                REFERENCES tasks(id, user_id)
                ON DELETE CASCADE,

            UNIQUE(task_id, prerequisite_task_id)
        )
    """)

    # DAILY STUDY AVAILABILITY TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS availability (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            study_date TEXT NOT NULL,
            available_hours REAL NOT NULL CHECK(available_hours >= 0),

            FOREIGN KEY (user_id) REFERENCES users(id)
                ON DELETE CASCADE,

            UNIQUE(user_id, study_date)
        )
    """)

    # INDEXES
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_courses_user
        ON courses(user_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_tasks_user
        ON tasks(user_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_tasks_course
        ON tasks(course_id)
    """)

    connection.commit()
    connection.close()


if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully!")
