# SOFTWARE DESIGN SPECIFICATION (SDS)

## Academic Workload Planner

**Course:** CSC3109 – Introduction to Software Engineering  
**University:** SZABIST University, Larkana Campus  
**Department:** Computer Science  
**Instructor:** Abdul Muqtadar  
**Version:** 1.0

---

## 1. Introduction

### 1.1 Purpose

This document describes the software architecture, database design, module responsibilities, algorithms, and security mechanisms of the Academic Workload Planner.

### 1.2 System Overview

Academic Workload Planner is a multi-user academic management application developed using Python and Streamlit.

It allows students to manage courses, tasks, deadlines, priorities, dependencies, study availability, schedules, and academic progress.

The application uses SQLite for data storage and JWT for authentication.

## 2. System Architecture

### 2.1 Architectural Style

The application follows a layered architecture.

The architecture consists of:

1. **Presentation Layer:** Streamlit interface through which users interact with the system.
2. **Authentication and Authorization Layer:** Handles user login, registration, JWT validation, and ownership checks.
3. **Business Logic Layer:** Handles priority calculation, workload analysis, dependencies, scheduling, conflict detection, and analytics.
4. **Data Access Layer:** Handles SQLite database operations and data persistence.

### 2.2 Architecture Diagram

```text
              STUDENT / USER
                    |
                    v
          +---------------------+
          |   Streamlit App     |
          |       app.py        |
          +---------------------+
                    |
                    v
          +---------------------+
          | Authentication and  |
          | Authorization       |
          | auth.py             |
          | authorization.py    |
          +---------------------+
                    |
                    v
          +---------------------+
          | Application Logic   |
          +---------------------+
          | management.py       |
          | priority.py         |
          | workload.py         |
          | dependencies.py     |
          | scheduling.py       |
          | conflicts.py        |
          | analytics.py        |
          +---------------------+
                    |
                    v
          +---------------------+
          | Database Layer      |
          | database.py         |
          +---------------------+
                    |
                    v
          +---------------------+
          | SQLite Database     |
          | academic_planner.db |
          +---------------------+
```

## 3. Module Design

### 3.1 app.py

**Responsibility:** Presentation layer.

- Displays the Streamlit interface.
- Provides registration and login views.
- Provides navigation between academic workflows.
- Displays user dashboard information.
- Handles logout and session state.

### 3.2 database.py

**Responsibility:** Database management.

- Establishes SQLite connections.
- Initializes database tables.
- Provides database connection functionality.
- Supports persistent storage.

### 3.3 auth.py

**Responsibility:** Authentication.

- Registers new users.
- Hashes passwords using bcrypt.
- Verifies login credentials.
- Generates JWT tokens.
- Validates token signatures and expiration.

### 3.4 authorization.py

**Responsibility:** Authorization and access control.

- Validates authentication tokens.
- Retrieves the authenticated user ID.
- Protects restricted operations.
- Prevents users from accessing another user's records.

### 3.5 management.py

**Responsibility:** Course and task management.

- Adds courses and tasks.
- Retrieves academic records.
- Updates existing records.
- Deletes records.
- Enforces user ownership in database operations.

### 3.6 priority.py

**Responsibility:** Task priority calculation.

- Calculates urgency.
- Considers task importance.
- Considers estimated effort.
- Produces a priority score for task ordering.

### 3.7 workload.py

**Responsibility:** Workload analysis.

- Stores daily study availability.
- Calculates daily workload.
- Calculates weekly workload.
- Identifies workload exceeding available capacity.

### 3.8 dependencies.py

**Responsibility:** Task dependency management.

- Creates prerequisite relationships.
- Validates task dependencies.
- Rejects self-dependencies.
- Prevents circular dependencies.
- Prevents completion when prerequisites remain incomplete.

### 3.9 scheduling.py

**Responsibility:** Study schedule generation.

- Retrieves pending tasks.
- Considers priority and deadlines.
- Considers remaining estimated effort.
- Considers task dependencies.
- Allocates work within daily capacity.
- Reports tasks that cannot be scheduled.

### 3.10 conflicts.py

**Responsibility:** Planning conflict detection.

- Detects overloaded days.
- Detects close deadlines.
- Detects insufficient preparation time.
- Detects dependency deadline conflicts.

### 3.11 analytics.py

**Responsibility:** Academic progress reporting.

- Calculates completed tasks.
- Calculates pending tasks.
- Calculates overdue tasks.
- Calculates remaining workload.
- Calculates completion percentage.

## 4. Database Design

### 4.1 Database Overview

The application uses SQLite as its relational database.

Database name:

`academic_planner.db`

The database stores user accounts, courses, tasks, study availability, and task dependencies.

### 4.2 Main Entities

**Users**

Stores account information.

- id (Primary Key)
- username
- email
- password_hash

**Courses**

Stores academic course information.

- id (Primary Key)
- user_id (Foreign Key)
- course_name
- course_code

**Tasks**

Stores academic task information.

- id (Primary Key)
- user_id (Foreign Key)
- course_id (Foreign Key)
- title
- due_date
- importance
- estimated_effort
- status

**Availability**

Stores the user's available study hours.

- id (Primary Key)
- user_id (Foreign Key)
- study_date
- available_hours

**Task Dependencies**

Stores prerequisite relationships between tasks.

- id (Primary Key)
- user_id (Foreign Key)
- task_id (Foreign Key)
- prerequisite_task_id (Foreign Key)

### 4.3 Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ COURSES : owns
    USERS ||--o{ TASKS : owns
    USERS ||--o{ AVAILABILITY : sets
    COURSES ||--o{ TASKS : contains
    TASKS ||--o{ TASK_DEPENDENCIES : has
    TASKS ||--o{ TASK_DEPENDENCIES : prerequisite

    USERS {
        int id PK
        string username
        string email
        string password_hash
    }

    COURSES {
        int id PK
        int user_id FK
        string course_name
        string course_code
    }

    TASKS {
        int id PK
        int user_id FK
        int course_id FK
        string title
        date due_date
        int importance
        float estimated_effort
        string status
    }

    AVAILABILITY {
        int id PK
        int user_id FK
        date study_date
        float available_hours
    }

    TASK_DEPENDENCIES {
        int id PK
        int user_id FK
        int task_id FK
        int prerequisite_task_id FK
    }
```

*Note: This is the logical data model. Actual column definitions and constraints are determined by database.py.*

## 5. UML Diagrams

### 5.1 Use Case Diagram

```mermaid
flowchart TD
    Student([Student])

    subgraph System["Academic Workload Planner"]
        A[Register Account]
        B[Login]
        C[Manage Courses]
        D[Manage Tasks]
        E[Calculate Priority]
        F[Analyze Workload]
        G[Manage Dependencies]
        H[Generate Schedule]
        I[Detect Conflicts]
        J[View Analytics]
        K[Logout]
    end

    Student --> A
    Student --> B
    Student --> C
    Student --> D
    Student --> E
    Student --> F
    Student --> G
    Student --> H
    Student --> I
    Student --> J
    Student --> K
```

### 5.2 Class/Module Relationship Diagram

```mermaid
classDiagram
    class App {
        +display_login()
        +display_dashboard()
        +handle_logout()
    }

    class Auth {
        +register_user()
        +login_user()
        +validate_token()
    }

    class Authorization {
        +require_authentication()
        +authorize_user()
    }

    class Management {
        +add_course()
        +get_courses()
        +update_course()
        +delete_course()
        +add_task()
        +get_tasks()
        +update_task()
        +delete_task()
    }

    class Priority {
        +calculate_priority()
    }

    class Workload {
        +set_availability()
        +calculate_daily_workload()
        +calculate_weekly_workload()
    }

    class Dependencies {
        +add_dependency()
        +can_complete_task()
        +complete_task()
    }

    class Scheduling {
        +generate_schedule()
    }

    class Conflicts {
        +detect_conflicts()
    }

    class Analytics {
        +get_analytics()
    }

    class Database {
        +get_connection()
        +initialize_database()
    }

    App --> Auth
    App --> Authorization
    App --> Management
    App --> Priority
    App --> Workload
    App --> Dependencies
    App --> Scheduling
    App --> Conflicts
    App --> Analytics

    Auth --> Database
    Management --> Database
    Workload --> Database
    Dependencies --> Database
    Scheduling --> Database
    Analytics --> Database
    Authorization --> Auth
```

## 6. Authentication Design

### 6.1 Registration Process

1. User enters registration information.
2. System validates the provided information.
3. System checks whether the username or email already exists.
4. Password is hashed using bcrypt.
5. User information is saved in SQLite.
6. Registration result is returned.

### 6.2 Login Process

1. User enters username and password.
2. System retrieves the matching user record.
3. Bcrypt verifies the entered password against the stored hash.
4. If credentials are valid, the system creates a JWT.
5. JWT includes the user ID, issue time, and expiration time.
6. The token is used for authenticated access.

### 6.3 Authentication Sequence Diagram

```mermaid
sequenceDiagram
    actor Student
    participant App as Streamlit App
    participant Auth as Authentication
    participant DB as SQLite Database

    Student->>App: Enter username and password
    App->>Auth: login_user()
    Auth->>DB: Retrieve user information
    DB-->>Auth: User record
    Auth->>Auth: Verify bcrypt password hash

    alt Valid credentials
        Auth->>Auth: Generate signed JWT
        Auth-->>App: Return token and user information
        App-->>Student: Display dashboard
    else Invalid credentials
        Auth-->>App: Authentication failed
        App-->>Student: Display error
    end
```

## 7. Authorization and Data Ownership

Authorization ensures that authenticated users can only access their own academic information.

### 7.1 Authorization Process

1. User submits a protected request.
2. System validates the JWT.
3. System retrieves the authenticated user ID.
4. Requested database operation is checked against user ownership.
5. Access is granted only when ownership is valid.

### 7.2 Data Isolation

The system applies user ownership checks to relevant database queries.

For example:

```sql
SELECT *
FROM courses
WHERE user_id = ?;
```

The authenticated user's ID is supplied as the parameter.

Update and delete operations also include ownership conditions.

This prevents one user from viewing, updating, or deleting another user's records.

## 8. Key Algorithms

### 8.1 Priority Calculation

The priority algorithm considers three factors:

- Urgency.
- Importance.
- Estimated effort.

The weighted score is calculated using the application's priority formula.

The resulting score is used to help order tasks.

### 8.2 Workload Calculation

Daily workload:

```text
Daily Workload = Sum of Estimated Effort
                 of Incomplete Tasks Due/Planned
                 for the Selected Day
```

Overload condition:

```text
Daily Workload > Available Study Hours
```

Weekly workload is calculated using the seven-day period.

### 8.3 Dependency Validation

The dependency algorithm checks:

1. Whether both tasks belong to the same user.
2. Whether a task depends on itself.
3. Whether the proposed relationship already exists.
4. Whether adding the relationship creates a circular dependency.

A dependent task cannot be completed until its prerequisites are completed.

### 8.4 Schedule Generation

The scheduling algorithm:

1. Retrieves pending tasks.
2. Considers task deadlines and priority.
3. Checks remaining estimated effort.
4. Checks prerequisite completion.
5. Checks daily available study hours.
6. Allocates work without exceeding daily capacity.
7. Reports tasks that cannot be scheduled.

### 8.5 Conflict Detection

The conflict detection module checks workload, deadlines, preparation time, and dependency deadlines.

## 9. Design Decisions

| Design Area | Selected Technology/Approach | Reason |
|---|---|---|
| Programming language | Python | Supports modular application development |
| User interface | Streamlit | Provides an interactive local interface |
| Database | SQLite | Suitable for local relational storage |
| Authentication | JWT | Supports signed authentication tokens |
| Password security | Bcrypt | Secure password hashing |
| Testing | Pytest | Supports unit and integration testing |
| Architecture | Layered architecture | Separates application responsibilities |

## 10. Conclusion

The Academic Workload Planner uses a modular, layered design to manage academic information and support student planning.

Its architecture separates interface operations, authentication, authorization, business logic, and database access.

The design supports maintainability, data integrity, user privacy, and reliable academic workload management.