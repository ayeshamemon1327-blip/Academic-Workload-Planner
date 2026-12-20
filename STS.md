# Software Testing Specification (STS)
## Academic Workload Planner

**Course:** CSC3109 – Introduction to Software Engineering  
**University:** SZABIST University, Larkana Campus  
**Instructor:** Abdul Muqtadar  
**Project:** Academic Workload Planner  

---

## 1. Introduction

### 1.1 Purpose

This Software Testing Specification defines the testing approach used to verify that the Academic Workload Planner works according to its Software Requirements Specification (SRS).

It describes the testing scope, environment, test cases, expected results, and actual execution results.

### 1.2 Testing Objectives

The main objectives are to:

- Verify that all major system functions work correctly.
- Confirm that authentication and authorization protect user data.
- Verify priority calculation and workload analysis.
- Test task dependencies and scheduling.
- Detect deadline and workload conflicts.
- Ensure users cannot access another user's information.
- Confirm that the system handles invalid inputs and tokens safely.

---

## 2. Testing Scope

The following modules are included in testing:

1. User registration and login.
2. JWT token generation and validation.
3. User authentication and authorization.
4. Course and task management.
5. Priority calculation.
6. Daily and weekly workload analysis.
7. Task dependencies.
8. Schedule generation.
9. Deadline and workload conflict detection.
10. User data isolation.
11. Analytics and progress information.

---

## 3. Testing Strategy

The project uses the following testing approaches.

### 3.1 Unit Testing

Individual functions and modules are tested separately to verify that they produce the expected results.

Examples include:

- Testing priority calculations.
- Testing workload calculations.
- Testing dependency validation.
- Testing JWT validation.
- Testing schedule generation.

### 3.2 Integration Testing

Related modules are tested together to confirm that they work correctly as a complete workflow.

For example, user registration, login, authentication, and protected operations are tested together.

### 3.3 Security Testing

Security-related tests verify that:

- Passwords are handled securely.
- Invalid or expired tokens are rejected.
- Unauthorized users cannot access protected operations.
- Users cannot access another user's records.

### 3.4 Regression Testing

The automated test suite is executed after changes to ensure that previously working functionality continues to work correctly.

---

## 4. Test Environment

| Component | Environment |
|---|---|
| Operating System | Windows |
| Programming Language | Python 3.14.6 |
| User Interface | Streamlit |
| Database | SQLite |
| Authentication | JWT |
| Password Security | bcrypt |
| Testing Framework | pytest |
| Development Environment | Local Computer |

### 4.1 Test Database

Tests use isolated test databases rather than the main application database.

Temporary database paths and test fixtures are used where required. This prevents automated tests from modifying normal application or demo data.

### 4.2 Test Execution Command

The complete test suite is executed using:

```powershell
python -m pytest -v
```

---

## 5. Test Cases

### 5.1 Authentication Tests

| Test ID | Test Description | Expected Result |
|---|---|---|
| TC-01 | Register a new user | User is registered successfully |
| TC-02 | Register with duplicate username | Registration is rejected |
| TC-03 | Login with valid credentials | Login succeeds |
| TC-04 | Login with invalid credentials | Login is rejected |
| TC-05 | Generate a JWT token | Valid token is generated |
| TC-06 | Validate a valid token | Token is accepted |
| TC-07 | Validate an invalid token | Token is rejected |
| TC-08 | Validate an expired token | Token is rejected |

### 5.2 Authorization Tests

| Test ID | Test Description | Expected Result |
|---|---|---|
| TC-09 | Access a protected operation with a valid token | Access is allowed |
| TC-10 | Access a protected operation without valid authentication | Access is denied |
| TC-11 | Request another user's protected data | Access is denied |

### 5.3 Priority Tests

| Test ID | Test Description | Expected Result |
|---|---|---|
| TC-12 | Calculate task priority | Correct priority score is returned |
| TC-13 | Test priority with different task values | Score reflects the supplied task values |
| TC-14 | Test priority input validation | Invalid values are handled correctly |

### 5.4 Workload Tests

| Test ID | Test Description | Expected Result |
|---|---|---|
| TC-15 | Set daily availability | Availability is saved |
| TC-16 | Calculate daily workload | Correct workload is returned |
| TC-17 | Calculate weekly workload | Weekly workload is calculated |
| TC-18 | Check overloaded workload | Overloaded condition is identified |

### 5.5 Dependency Tests

| Test ID | Test Description | Expected Result |
|---|---|---|
| TC-19 | Add a valid task dependency | Dependency is saved |
| TC-20 | Add a self-dependency | Dependency is rejected |
| TC-21 | Add a circular dependency | Dependency is rejected |
| TC-22 | Complete a task before its prerequisite | Completion is prevented |

### 5.6 Scheduling Tests

| Test ID | Test Description | Expected Result |
|---|---|---|
| TC-23 | Generate a schedule | Schedule is generated |
| TC-24 | Generate schedule with invalid duration | Invalid duration is rejected |
| TC-25 | Check daily capacity during scheduling | Daily capacity is not exceeded |
| TC-26 | Schedule tasks with dependencies | Dependency order is respected |
| TC-27 | Handle tasks that cannot be scheduled | Unschedulable tasks are reported |

### 5.7 Conflict Detection Tests

| Test ID | Test Description | Expected Result |
|---|---|---|
| TC-28 | Detect dependency deadline conflict | Conflict is reported |
| TC-29 | Check completed tasks | Completed tasks are not reported as active conflicts |
| TC-30 | Check a user with no tasks | No task conflicts are reported |

### 5.8 Integration and User Isolation Tests

| Test ID | Test Description | Expected Result |
|---|---|---|
| TC-31 | Test registration and login workflow | Complete workflow succeeds |
| TC-32 | Test protected user operations | Only authenticated access is allowed |
| TC-33 | Test user data isolation | Each user accesses only their own records |
| TC-34 | Test task and course operations | User's records remain associated with the correct account |

*Note: The test suite contains additional individual cases within these testing areas. The tables describe the major test scenarios rather than assigning one row to every pytest function.*

---

## 6. Test Data

The following types of test data are used:

| Test Data | Purpose |
|---|---|
| Valid username and password | Test successful registration and login |
| Duplicate username | Test duplicate account prevention |
| Invalid credentials | Test login rejection |
| Valid JWT token | Test successful authentication |
| Invalid and expired tokens | Test token rejection |
| Different task priorities | Test priority calculation |
| Different available hours | Test workload analysis |
| Tasks with prerequisites | Test dependency handling |
| Tasks with different deadlines | Test scheduling and conflict detection |
| Multiple user accounts | Test user data isolation |

---

## 7. Test Execution Results

The complete automated test suite was executed using pytest.

### 7.1 Final Execution Summary

| Result | Actual Output |
|---|---:|
| Total Tests Passed | 46 |
| Tests Failed | 0 |
| Warnings | 0 |
| Execution Time | 6.76 seconds |

<badge color="success">All 46 tests passed</badge>

### 7.2 Execution Command

```powershell
python -m pytest -v
```

### 7.3 Result

The complete test suite executed successfully. All 46 tests passed without failures or warnings.

This confirms that the tested authentication, authorization, priority, workload, dependency, scheduling, conflict detection, integration, and user-isolation functions behaved as expected.

---

## 8. Requirements-to-Test Traceability

| Requirement | Related Test Area |
|---|---|
| FR-01: Course and Task Management | Integration and management tests |
| FR-02: Priority Calculation | Priority tests |
| FR-03: Workload Analysis | Workload tests |
| FR-04: Conflict Detection | Conflict tests |
| FR-05: Schedule Generation | Scheduling tests |
| FR-06: Task Dependencies | Dependency tests |
| FR-07: Progress Analytics | Analytics functionality |
| FR-08: User Registration and Login | Authentication tests |
| FR-09: JWT Authentication | Token tests |
| FR-10: Protected System Operations | Authorization tests |
| FR-11: Logout and Session Handling | Authentication and application session handling |

---

## 9. Defect Handling

When a test fails, the related module is inspected to identify the cause.

The implementation is corrected, and the affected test is executed again. After correction, the complete test suite is run to check that the changes have not affected other functionality.

---

## 10. Conclusion

The Academic Workload Planner was tested using automated unit, integration, and security-related tests.

The final test execution reported **46 passed, 0 failed, and 0 warnings**.

The results demonstrate that the tested system functions operate successfully and satisfy the corresponding software requirements.