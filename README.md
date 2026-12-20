# Academic Workload Planner

## 1. Project Overview

Academic Workload Planner is a multi-user web application developed using Python and Streamlit. It helps students organize courses, manage academic tasks, calculate task priorities, monitor study workload, manage dependencies, and generate study schedules.

The application uses SQLite for data storage and JWT-based authentication for secure user access.

## 2. Main Features

- User registration and login.
- Password hashing and JWT authentication.
- Course and task management (Create, Read, Update, Delete).
- Task priority calculation.
- Daily and weekly workload monitoring.
- Study availability management.
- Task dependency management.
- Detection of scheduling conflicts.
- Automatic study schedule generation.
- Academic progress analytics.
- User data isolation and authorization.

## 3. Technologies Used

- **Programming Language:** Python
- **Frontend:** Streamlit
- **Database:** SQLite
- **Authentication:** JWT
- **Password Security:** Bcrypt
- **Testing:** Pytest
- **Version Control:** Git and GitHub
- **CI:** GitHub Actions

## 4. Project Structure

```text
Academic_Workload_Planner/
│
├── app.py
├── database.py
├── auth.py
├── authorization.py
├── management.py
├── priority.py
├── workload.py
├── dependencies.py
├── scheduling.py
├── conflicts.py
├── analytics.py
├── seed_demo.py
│
├── academic_planner.db
│
├── test_auth.py
├── test_authorization.py
├── test_conflicts.py
├── test_dependencies.py
├── test_dependency_cycles.py
├── test_integration.py
├── test_priority.py
├── test_scheduling.py
├── test_user_isolation.py
├── test_workload.py
│
├── requirements.txt
└── README.md
```

## 5. Installation

Make sure Python is installed.

Open PowerShell in the project directory.

Install the required dependencies:

```powershell
python -m pip install -r requirements.txt
```

## 6. Database Setup

Initialize the database and create demonstration accounts with sample data:

```powershell
python seed_demo.py
```

This creates two demonstration users, seven courses per user, academic tasks, and study availability records.

## 7. Run the Application

Execute:

```powershell
python -m streamlit run app.py
```

Open the following address in your browser:

```text
http://localhost:8502
```

## 8. Demonstration Accounts

**Account 1**

- Username: `demo_student_1`
- Password: `DemoStudent123!`

**Account 2**

- Username: `demo_student_2`
- Password: `DemoStudent123!`

Both accounts contain separate academic records.

## 9. Run Automated Tests

Execute the complete test suite:

```powershell
python -m pytest -v
```

Latest test results:

```text
46 passed
0 failed
0 warnings
```

The tests cover authentication, authorization, user data isolation, priority calculation, workload management, dependencies, scheduling, conflicts, and integration.

## 10. Security

- Passwords are stored as bcrypt hashes.
- JWT tokens are signed using HS256.
- Tokens include expiration information.
- Invalid, malformed, and expired tokens are rejected.
- User-owned records are protected through ownership checks.
- Users cannot access or modify another user's academic records.

Set a suitable JWT secret through the environment rather than committing a real secret to the repository.

## 11. Project Objective

The objective of this project is to develop a secure and organized academic planning system that helps students manage their workload, prioritize tasks, identify scheduling problems, and monitor academic progress.

**Developed for:** CSC3109 – Introduction to Software Engineering  
**University:** SZABIST University, Larkana Campus