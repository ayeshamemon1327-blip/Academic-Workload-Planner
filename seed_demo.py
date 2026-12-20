
import random
from datetime import date, timedelta

from database import initialize_database, get_connection
from auth import register_user
from management import add_course, get_courses, add_task, get_tasks
from workload import set_availability


# ---------------- DEMO ACCOUNTS ----------------

DEMO_USERS = [
    {
        "username": "demo_student_1",
        "email": "demo1@example.com",
        "password": "DemoStudent123!"
    },
    {
        "username": "demo_student_2",
        "email": "demo2@example.com",
        "password": "DemoStudent123!"
    }
]


# ---------------- COURSE DATA ----------------

COURSES = [
    ("Database Systems", "DBMS"),
    ("Data Structures", "DS"),
    ("Operating Systems", "OS"),
    ("Computer Networks", "CN"),
    ("Software Engineering", "SE"),
    ("Artificial Intelligence", "AI"),
    ("Information Security", "IS")
]


TASK_TITLES = [
    "Lecture Notes Review",
    "Chapter Summary",
    "Practice Questions",
    "Assignment Preparation",
    "Quiz Preparation",
    "Lab Exercise",
    "Research Reading",
    "Concept Revision",
    "Case Study Analysis",
    "Project Milestone",
    "Presentation Preparation",
    "Final Topic Review"
]


# ---------------- USER MANAGEMENT ----------------

def get_user_id(username):

    connection = get_connection()

    try:
        user = connection.execute(
            """
            SELECT id
            FROM users
            WHERE username = ?
            """,
            (username,)
        ).fetchone()

        return user["id"] if user else None

    finally:
        connection.close()


def create_demo_user(user_data):

    success, message = register_user(
        user_data["username"],
        user_data["email"],
        user_data["password"]
    )

    user_id = get_user_id(user_data["username"])

    if user_id is None:
        raise RuntimeError(
            f"Could not create demo account: {message}"
        )

    if success:
        print(f"Created account: {user_data['username']}")
    else:
        print(f"Using existing account: {user_data['username']}")

    return user_id


# ---------------- COURSE SEEDING ----------------

def seed_courses(user_id):

    existing_courses = get_courses(user_id)

    course_map = {
        course["course_code"]: course["id"]
        for course in existing_courses
    }

    for course_name, course_code in COURSES:

        if course_code not in course_map:

            success, message = add_course(
                user_id,
                course_name,
                course_code
            )

            if not success:
                raise RuntimeError(message)

            existing_courses = get_courses(user_id)

            for course in existing_courses:
                if course["course_code"] == course_code:
                    course_map[course_code] = course["id"]
                    break

    return course_map


# ---------------- TASK SEEDING ----------------

def seed_tasks(user_id, course_map, user_number):

    existing_tasks = get_tasks(user_id)

    existing_task_keys = {
        (task["course_id"], task["title"])
        for task in existing_tasks
    }

    total_added = 0

    for course_index, (course_name, course_code) in enumerate(COURSES):

        course_id = course_map[course_code]

        generator = random.Random(
            2026 + user_number * 100 + course_index
        )

        number_of_tasks = generator.randint(8, 12)

        selected_titles = generator.sample(
            TASK_TITLES,
            number_of_tasks
        )

        for title_index, title in enumerate(selected_titles):

            if (course_id, title) in existing_task_keys:
                continue

            due_offset = generator.randint(1, 30)

            due_date = date.today() + timedelta(
                days=due_offset
            )

            importance = generator.randint(1, 5)

            estimated_effort = round(
                generator.uniform(1.0, 4.0),
                1
            )

            status_choice = generator.random()

            if status_choice < 0.15:
                status = "Completed"
            elif status_choice < 0.35:
                status = "In Progress"
            else:
                status = "Pending"

            success, message = add_task(
                user_id,
                course_id,
                title,
                due_date.isoformat(),
                importance,
                estimated_effort,
                status
            )

            if not success:
                raise RuntimeError(
                    f"Could not add task '{title}': {message}"
                )

            existing_task_keys.add((course_id, title))
            total_added += 1

    return total_added


# ---------------- STUDY AVAILABILITY ----------------

def seed_availability(user_id):

    for day_number in range(30):

        study_date = date.today() + timedelta(
            days=day_number
        )

        available_hours = 3 if study_date.weekday() < 5 else 4

        set_availability(
            user_id,
            study_date.isoformat(),
            available_hours
        )


# ---------------- MAIN FUNCTION ----------------

def seed_demo_data():

    initialize_database()

    print("\nACADEMIC WORKLOAD PLANNER")
    print("Creating demonstration dataset...\n")

    for user_number, user_data in enumerate(
        DEMO_USERS,
        start=1
    ):

        user_id = create_demo_user(user_data)

        course_map = seed_courses(user_id)

        tasks_added = seed_tasks(
            user_id,
            course_map,
            user_number
        )

        seed_availability(user_id)

        print(f"\nUser: {user_data['username']}")
        print(f"Courses: {len(course_map)}")
        print(f"New tasks added: {tasks_added}")
        print("Study availability: 30 days")

    print("\nDemo dataset created successfully!")

    print("\nDEMO LOGIN DETAILS")

    for user in DEMO_USERS:
        print(f"\nUsername: {user['username']}")
        print(f"Password: {user['password']}")

    print("\nYou can now log in to your application.")


if __name__ == "__main__":
    seed_demo_data()
