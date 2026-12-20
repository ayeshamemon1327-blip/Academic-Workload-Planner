
import streamlit as st
from datetime import date

from database import initialize_database
from auth import register_user, login_user
from authorization import require_authentication

from management import (
    add_course, get_courses, update_course, delete_course,
    add_task, get_tasks, update_task, delete_task
)

from priority import calculate_priority

from workload import (
    set_availability,
    calculate_daily_workload,
    calculate_weekly_workload
)

from dependencies import add_dependency, complete_task
from scheduling import generate_schedule
from analytics import get_progress_analytics
from conflicts import detect_planning_problems


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Academic Workload Planner",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# PROFESSIONAL DESIGN
# =====================================================

st.markdown("""
<style>
.stApp {
    background-color: #F0F4FA;
    color: #14213D;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1 {
    color: #102A56 !important;
    font-size: 38px !important;
    font-weight: 850 !important;
}

h2 {
    color: #153B75 !important;
    font-size: 29px !important;
    font-weight: 800 !important;
}

h3 {
    color: #174EA6 !important;
    font-size: 23px !important;
    font-weight: 750 !important;
}

p, label, li, .stMarkdown {
    font-size: 17px;
}

.stTextInput label,
.stNumberInput label,
.stDateInput label,
.stSelectbox label,
.stSlider label,
.stRadio label {
    color: #17365D !important;
    font-size: 17px !important;
    font-weight: 700 !important;
}

.stTextInput input,
.stNumberInput input,
.stDateInput input {
    min-height: 48px;
    border: 2px solid #B8C9E2;
    border-radius: 10px;
    background-color: #FFFFFF;
    color: #14213D;
    font-size: 17px;
}

.stSelectbox div[data-baseweb="select"] {
    min-height: 48px;
    font-size: 17px;
}

.stButton button,
.stFormSubmitButton button {
    background: linear-gradient(135deg, #155EEF, #0879D9);
    color: white !important;
    border: none;
    border-radius: 10px;
    min-height: 48px;
    font-size: 17px;
    font-weight: 750;
    padding: 10px 22px;
    transition: 0.2s ease;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background: #0B3D91;
    color: white !important;
    border: none;
    transform: translateY(-2px);
}

div[data-testid="stForm"] {
    background-color: #FFFFFF;
    border: 2px solid #D6E3F5;
    border-radius: 15px;
    padding: 25px;
    box-shadow: 0 5px 18px rgba(15, 45, 90, 0.07);
}

div[data-testid="stExpander"] {
    background-color: #FFFFFF;
    border: 1px solid #C8D8EE;
    border-radius: 12px;
    margin-bottom: 12px;
}

div[data-testid="stExpander"] summary {
    color: #123A70;
    font-size: 18px;
    font-weight: 750;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0B1F3A, #123D73);
}

section[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

section[data-testid="stSidebar"] label {
    font-size: 17px !important;
    font-weight: 650 !important;
}

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 2px solid #D7E5F7;
    border-left: 6px solid #1769E0;
    border-radius: 13px;
    padding: 20px;
    box-shadow: 0 5px 15px rgba(15, 45, 90, 0.06);
}

div[data-testid="stMetricLabel"] {
    color: #365578;
    font-size: 17px;
    font-weight: 700;
}

div[data-testid="stMetricValue"] {
    color: #1049A0;
    font-size: 32px;
    font-weight: 850;
}

button[data-baseweb="tab"] {
    font-size: 18px !important;
    font-weight: 750 !important;
    color: #174EA6 !important;
    padding: 12px 22px;
}

div[data-testid="stDataFrame"] {
    border: 2px solid #D6E3F5;
    border-radius: 12px;
}

hr {
    border-color: #C7D8EF;
}

div[data-testid="stAlert"] {
    border-radius: 10px;
    font-size: 16px;
}

.stSlider {
    padding-top: 8px;
    padding-bottom: 8px;
}

.login-title {
    color: #FFFFFF;
    background: linear-gradient(135deg, #102A56, #1769E0);
    padding: 28px 20px;
    border-radius: 16px;
    text-align: center;
    font-size: 32px;
    font-weight: 850;
    margin-bottom: 10px;
}

.login-subtitle {
    text-align: center;
    color: #54708F;
    font-size: 18px;
    margin-bottom: 25px;
}

.section-banner {
    background: linear-gradient(110deg, #102A56, #1769E0);
    color: white;
    padding: 20px 25px;
    border-radius: 14px;
    margin-bottom: 22px;
}

.section-banner h2 {
    color: white !important;
    margin: 0;
}

.section-banner p {
    color: #DCEBFF;
    margin: 5px 0 0 0;
    font-size: 16px;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# DATABASE AND SESSION
# =====================================================

initialize_database()

if "token" not in st.session_state:
    st.session_state.token = None

if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "username" not in st.session_state:
    st.session_state.username = None


# =====================================================
# PAGE BANNER
# =====================================================

def page_banner(title, subtitle):

    st.markdown(
        f"""
        <div class="section-banner">
            <h2>{title}</h2>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


# =====================================================
# LOGIN AND REGISTRATION
# =====================================================

def show_authentication():

    left, center, right = st.columns([1, 2, 1])

    with center:

        st.markdown(
            """
            <div class="login-title">
                📚 Academic Workload Planner
            </div>
            <div class="login-subtitle">
                Organize your courses, assignments and study workload.
            </div>
            """,
            unsafe_allow_html=True
        )

        login_tab, register_tab = st.tabs(
            ["🔐 LOGIN", "✚ CREATE ACCOUNT"]
        )

        with login_tab:

            st.subheader("Welcome Back")
            st.caption("Enter your account details to continue.")

            with st.form("login_form"):

                username = st.text_input("Username")

                password = st.text_input(
                    "Password",
                    type="password"
                )

                submitted = st.form_submit_button(
                    "LOGIN TO ACCOUNT",
                    use_container_width=True
                )

                if submitted:

                    result = login_user(username, password)

                    if result:

                        st.session_state.token = result["token"]
                        st.session_state.user_id = result["user_id"]
                        st.session_state.username = result["username"]

                        st.success("Login successful!")
                        st.rerun()

                    else:
                        st.error("Invalid username or password.")

        with register_tab:

            st.subheader("Create Your Account")

            st.caption(
                "Register to start managing your academic workload."
            )

            with st.form("register_form"):

                new_username = st.text_input("Choose Username")
                email = st.text_input("Email Address")

                new_password = st.text_input(
                    "Create Password",
                    type="password"
                )

                submitted = st.form_submit_button(
                    "CREATE ACCOUNT",
                    use_container_width=True
                )

                if submitted:

                    success, message = register_user(
                        new_username,
                        email,
                        new_password
                    )

                    if success:
                        st.success(message)
                    else:
                        st.error(message)

        st.markdown(
            """
            <p style="text-align:center;color:#718096;
            font-size:14px;margin-top:25px;">
            Academic Workload Planner | Student Project
            </p>
            """,
            unsafe_allow_html=True
        )


# =====================================================
# COURSE MANAGEMENT
# =====================================================

def course_page(user_id):

    page_banner(
        "Course Management",
        "Add, view, update and manage your courses."
    )

    st.subheader("➕ Add New Course")

    with st.form("add_course_form"):

        course_name = st.text_input("Course Name")
        course_code = st.text_input("Course Code")

        submitted = st.form_submit_button("ADD COURSE")

        if submitted:

            if course_name.strip() and course_code.strip():

                success, message = add_course(
                    user_id,
                    course_name,
                    course_code
                )

                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

            else:
                st.warning(
                    "Enter both course name and course code."
                )

    st.divider()
    st.subheader("📚 Your Courses")

    courses = get_courses(user_id)

    if not courses:
        st.info("No courses added yet.")
        return

    for course in courses:

        with st.expander(
            f"📘 {course['course_name']} ({course['course_code']})"
        ):

            with st.form(f"edit_course_{course['id']}"):

                name = st.text_input(
                    "Course Name",
                    value=course["course_name"]
                )

                code = st.text_input(
                    "Course Code",
                    value=course["course_code"]
                )

                submitted = st.form_submit_button("UPDATE COURSE")

                if submitted:

                    updated = update_course(
                        user_id,
                        course["id"],
                        name,
                        code
                    )

                    if updated:
                        st.success("Course updated.")
                        st.rerun()
                    else:
                        st.error("Course could not be updated.")

            if st.button(
                "DELETE COURSE",
                key=f"delete_course_{course['id']}"
            ):

                if delete_course(user_id, course["id"]):
                    st.success("Course deleted.")
                    st.rerun()
                else:
                    st.error("Course could not be deleted.")


# =====================================================
# TASK MANAGEMENT
# =====================================================

def task_page(user_id):

    page_banner(
        "Task Management",
        "Add assignments, set deadlines and manage task progress."
    )

    courses = get_courses(user_id)

    if not courses:
        st.warning("Add a course before adding tasks.")
        return

    course_options = {
        f"{course['course_name']} ({course['course_code']})":
        course["id"]
        for course in courses
    }

    st.subheader("➕ Add New Task")

    with st.form("add_task_form"):

        selected_course = st.selectbox(
            "Select Course",
            list(course_options.keys())
        )

        title = st.text_input("Task Title")

        due_date = st.date_input(
            "Due Date",
            value=date.today()
        )

        importance = st.slider(
            "Importance",
            min_value=1,
            max_value=5,
            value=3
        )

        effort = st.number_input(
            "Estimated Effort (Hours)",
            min_value=0.1,
            value=2.0,
            step=0.5
        )

        submitted = st.form_submit_button("ADD TASK")

        if submitted:

            if title.strip():

                success, message = add_task(
                    user_id,
                    course_options[selected_course],
                    title,
                    str(due_date),
                    importance,
                    effort
                )

                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

            else:
                st.warning("Enter a task title.")

    st.divider()
    st.subheader("📋 Your Tasks")

    tasks = get_tasks(user_id)

    if not tasks:
        st.info("No tasks added yet.")
        return

    for task in tasks:

        with st.expander(f"📝 {task['title']}"):

            st.write("**Course:**", task["course_name"])
            st.write("**Due Date:**", task["due_date"])
            st.write("**Importance:**", task["importance"])

            st.write(
                "**Estimated Effort:**",
                task["estimated_effort"],
                "hours"
            )

            st.write("**Status:**", task["status"])

            priority = calculate_priority(
                task["due_date"],
                task["importance"],
                task["estimated_effort"]
            )

            st.metric("Priority Score", priority)

            if task["status"] != "Completed":

                with st.form(f"edit_task_{task['id']}"):

                    new_title = st.text_input(
                        "Task Title",
                        value=task["title"]
                    )

                    new_due_date = st.date_input(
                        "Due Date",
                        value=date.fromisoformat(task["due_date"]),
                        key=f"due_{task['id']}"
                    )

                    new_importance = st.slider(
                        "Importance",
                        1,
                        5,
                        value=task["importance"],
                        key=f"importance_{task['id']}"
                    )

                    new_effort = st.number_input(
                        "Estimated Effort",
                        min_value=0.1,
                        value=float(task["estimated_effort"]),
                        step=0.5,
                        key=f"effort_{task['id']}"
                    )

                    new_status = st.selectbox(
                        "Status",
                        ["Pending", "In Progress"],
                        index=(
                            0 if task["status"] == "Pending" else 1
                        ),
                        key=f"status_{task['id']}"
                    )

                    submitted = st.form_submit_button("UPDATE TASK")

                    if submitted:

                        updated = update_task(
                            user_id,
                            task["id"],
                            new_title,
                            str(new_due_date),
                            new_importance,
                            new_effort,
                            new_status
                        )

                        if updated:
                            st.success("Task updated.")
                            st.rerun()
                        else:
                            st.error("Task could not be updated.")

                if st.button(
                    "MARK AS COMPLETED",
                    key=f"complete_{task['id']}"
                ):

                    success, message = complete_task(
                        user_id,
                        task["id"]
                    )

                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

            if st.button(
                "DELETE TASK",
                key=f"delete_task_{task['id']}"
            ):

                if delete_task(user_id, task["id"]):
                    st.success("Task deleted.")
                    st.rerun()
                else:
                    st.error("Task could not be deleted.")

    st.divider()
    st.subheader("🔗 Task Dependencies")

    if len(tasks) >= 2:

        task_options = {
            f"{task['title']} (ID: {task['id']})": task["id"]
            for task in tasks
        }

        with st.form("dependency_form"):

            dependent_task = st.selectbox(
                "Task that depends on another task",
                list(task_options.keys())
            )

            prerequisite_task = st.selectbox(
                "Prerequisite Task",
                list(task_options.keys())
            )

            submitted = st.form_submit_button("ADD DEPENDENCY")

            if submitted:

                success, message = add_dependency(
                    user_id,
                    task_options[dependent_task],
                    task_options[prerequisite_task]
                )

                if success:
                    st.success(message)
                else:
                    st.error(message)

    else:
        st.info(
            "Add at least two tasks to create a dependency."
        )


# =====================================================
# WORKLOAD MANAGEMENT
# =====================================================

def workload_page(user_id):

    page_banner(
        "Daily and Weekly Workload",
        "Compare your assigned workload with available study hours."
    )

    st.subheader("⏰ Set Daily Availability")

    with st.form("availability_form"):

        study_date = st.date_input(
            "Study Date",
            value=date.today()
        )

        available_hours = st.number_input(
            "Available Study Hours",
            min_value=0.0,
            value=2.0,
            step=0.5
        )

        submitted = st.form_submit_button("SAVE AVAILABILITY")

        if submitted:

            set_availability(
                user_id,
                study_date,
                available_hours
            )

            st.success("Availability saved.")

    st.divider()
    st.subheader("Daily Workload")

    selected_date = st.date_input(
        "Select Date",
        value=date.today(),
        key="daily_workload_date"
    )

    daily = calculate_daily_workload(
        user_id,
        selected_date
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Workload",
        f"{daily['total_workload']} hours"
    )

    col2.metric(
        "Available Hours",
        f"{daily['available_hours']} hours"
    )

    col3.metric(
        "Overloaded",
        "YES" if daily["overloaded"] else "NO"
    )

    st.divider()
    st.subheader("Weekly Workload")

    weekly_start = st.date_input(
        "Week Starting",
        value=date.today(),
        key="weekly_start"
    )

    weekly = calculate_weekly_workload(
        user_id,
        weekly_start
    )

    st.dataframe(
        weekly,
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# SCHEDULE RECOMMENDATIONS
# =====================================================

def schedule_page(user_id):

    page_banner(
        "Schedule Recommendations",
        "View task allocations based on priority, dependencies and capacity."
    )

    start_date = st.date_input(
        "Schedule Starting Date",
        value=date.today()
    )

    if st.button("GENERATE SCHEDULE"):

        result = generate_schedule(
            user_id,
            start_date,
            7
        )

        st.subheader("Recommended Schedule")

        if result["schedule"]:

            st.dataframe(
                result["schedule"],
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No tasks could be scheduled.")

        st.subheader("Unscheduled Tasks")

        if result["unscheduled_tasks"]:

            for task in result["unscheduled_tasks"]:
                st.warning(task)

        else:
            st.success("All eligible tasks were scheduled.")


# =====================================================
# DASHBOARD AND ANALYTICS
# =====================================================

def dashboard_page(user_id):

    page_banner(
        "Academic Workload Dashboard",
        "Overview of your academic tasks and progress."
    )

    analytics = get_progress_analytics(user_id)

    st.subheader("Academic Progress")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Tasks",
        analytics["total_tasks"]
    )

    col2.metric(
        "Completed Tasks",
        analytics["completed_tasks"]
    )

    col3.metric(
        "Pending Tasks",
        analytics["pending_tasks"]
    )

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Completion",
        f"{analytics['completion_percentage']}%"
    )

    col5.metric(
        "Overdue Tasks",
        analytics["overdue_tasks"]
    )

    col6.metric(
        "Remaining Workload",
        f"{analytics['remaining_workload']} hours"
    )

    st.divider()

    # FR-04: Planning Problem Detection

    st.subheader("Planning Problem Detection")

    problems = detect_planning_problems(user_id)

    if problems:

        for problem in problems:

            st.warning(
                f"**{problem['type']}**\n\n"
                f"Date: {problem['date']}\n\n"
                f"{problem['message']}"
            )

    else:
        st.success("No planning problems detected.")


# =====================================================
# MAIN APPLICATION
# =====================================================

if st.session_state.token is None:

    show_authentication()

else:

    token = st.session_state.token

    user_id = require_authentication(token)

    if user_id is None:

        st.session_state.token = None
        st.session_state.user_id = None
        st.session_state.username = None

        st.error(
            "Your session is invalid or expired. Please log in again."
        )

        st.rerun()

    else:

        st.session_state.user_id = user_id

        st.sidebar.markdown(
            """
            <h1 style="color:white !important;font-size:27px !important;">
            📚 Academic Planner
            </h1>
            """,
            unsafe_allow_html=True
        )

        st.sidebar.write("")

        st.sidebar.write(
            f"Logged in as: {st.session_state.username}"
        )

        st.sidebar.divider()

        page = st.sidebar.radio(
            "MAIN NAVIGATION",
            [
                "Dashboard",
                "Courses",
                "Tasks",
                "Workload",
                "Schedule"
            ]
        )

        st.sidebar.divider()

        if st.sidebar.button(
            "LOGOUT",
            use_container_width=True
        ):

            st.session_state.token = None
            st.session_state.user_id = None
            st.session_state.username = None

            st.rerun()

        if page == "Dashboard":
            dashboard_page(user_id)

        elif page == "Courses":
            course_page(user_id)

        elif page == "Tasks":
            task_page(user_id)

        elif page == "Workload":
            workload_page(user_id)

        elif page == "Schedule":
            schedule_page(user_id)
