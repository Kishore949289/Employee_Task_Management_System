# Employee Task Management System

A modular Core Python project with a browser frontend. It uses only Python's standard library; no Flask, Django, database server, npm, or third-party Python packages are needed.

## Run in VS Code
1. Extract this ZIP.
2. Open the `Employee_Task_Management_System` folder in VS Code.
3. Install Python 3.10+.
4. Open the terminal and run `python run.py`.
5. Visit http://127.0.0.1:8000.

**Default admin:** `admin` / `Admin@123`  
**New employee initial password:** `Welcome@123`  
Change passwords after first login. Employee accounts are created by Admin.

Records are stored in JSON files in `data/`. The first run creates the files and the default admin. `app.log` records application activity. Stop the server with Ctrl+C.

## Features
- Admin and employee login with role-based authorization.
- Employee create, view, search, update and delete.
- Task create, assign, priority, deadline, status and delete.
- Employee task lists and status updates.
- Dashboard counts, overdue tasks, completion percentage and employee reports.
- Password hashing, validation, exception handling, logging and automated tests.

## Project structure
- `app/` — modular Python application, models, services, storage, authentication, reports and concept demonstrations.
- `frontend/` — HTML, CSS and JavaScript user interface.
- `data/` — JSON persistent data created on first run.
- `tests/` — unit tests.
- `REQUIREMENTS_CHECKLIST.md` — requirement-by-requirement mapping.

This is a local learning/demo project, not hardened for public internet deployment.
