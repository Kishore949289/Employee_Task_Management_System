from datetime import datetime, timezone
from .auth import hash_password, verify_password
from .errors import AuthenticationError, ConflictError, NotFoundError, ValidationError, AuthorizationError
from .models import Employee, Task
from .reports import ReportGenerator
from .validation import required_text, validate_deadline, validate_email, validate_employee_id, validate_password, validate_priority, validate_status

class EmployeeService:
    def __init__(self, repository):
        self.repository = repository

    def all(self):
        return self.repository.load("employees")

    def get(self, employee_id):
        employee_id = validate_employee_id(employee_id)
        found = next((e for e in self.all() if e["employee_id"] == employee_id), None)
        if found is None:
            raise NotFoundError("Employee not found.")
        return found

    def search(self, query=""):
        query = (query or "").strip().lower()
        return [e for e in self.all() if query in e["employee_id"].lower() or query in e["name"].lower()]

    def create(self, name, email, department, password="Welcome@123"):
        employees = self.all()
        email = validate_email(email)
        if any(e["email"] == email for e in employees):
            raise ConflictError("An employee with this email already exists.")
        numbers = [int(e["employee_id"][3:]) for e in employees if e["employee_id"].startswith("EMP") and e["employee_id"][3:].isdigit()]
        employee = Employee(
            employee_id=f"EMP{max(numbers + [0]) + 1:04d}",
            name=required_text(name, "Name"),
            email=email,
            department=required_text(department, "Department"),
            password_hash=hash_password(password)
        ).to_dict()
        employees.append(employee)
        self.repository.save("employees", employees)
        return employee

    def update(self, employee_id, **changes):
        employees = self.all()
        employee_id = validate_employee_id(employee_id)
        employee = next((e for e in employees if e["employee_id"] == employee_id), None)
        if employee is None:
            raise NotFoundError("Employee not found.")
        if "name" in changes:
            employee["name"] = required_text(changes["name"], "Name")
        if "email" in changes:
            email = validate_email(changes["email"])
            if any(e["email"] == email and e["employee_id"] != employee_id for e in employees):
                raise ConflictError("An employee with this email already exists.")
            employee["email"] = email
        if "department" in changes:
            employee["department"] = required_text(changes["department"], "Department")
        if changes.get("password"):
            employee["password_hash"] = hash_password(changes["password"])
        self.repository.save("employees", employees)
        return employee

    def delete(self, employee_id):
        employee = self.get(employee_id)
        self.repository.save("employees", [e for e in self.all() if e["employee_id"] != employee["employee_id"]])
        tasks = self.repository.load("tasks")
        for task in tasks:
            if task.get("assigned_to") == employee["employee_id"]:
                task["assigned_to"] = None
        self.repository.save("tasks", tasks)

    def authenticate(self, employee_id, password):
        employee = self.get(employee_id)
        if not verify_password(password, employee["password_hash"]):
            raise AuthenticationError("Invalid employee ID or password.")
        return {"id": employee["employee_id"], "name": employee["name"], "username": employee["employee_id"],
                "role": "employee", "email": employee["email"], "department": employee["department"]}


class TaskService:
    def __init__(self, repository, employee_service, report_generator=None):
        self.repository = repository
        self.employee_service = employee_service
        self.reports = report_generator or ReportGenerator()

    def all(self):
        return self.repository.load("tasks")

    def get(self, task_id):
        task = next((t for t in self.all() if t["task_id"] == task_id), None)
        if task is None:
            raise NotFoundError("Task not found.")
        return task

    def create(self, title, description, assigned_to, priority, deadline):
        tasks = self.all()
        if assigned_to:
            self.employee_service.get(assigned_to)
        nums = [int(t["task_id"][4:]) for t in tasks if t["task_id"].startswith("TASK") and t["task_id"][4:].isdigit()]
        task = Task(
            task_id=f"TASK{max(nums + [0]) + 1:04d}",
            title=required_text(title, "Title", 160),
            description=(description or "").strip(),
            assigned_to=validate_employee_id(assigned_to) if assigned_to else None,
            priority=validate_priority(priority),
            deadline=validate_deadline(deadline)
        ).to_dict()
        tasks.append(task)
        self.repository.save("tasks", tasks)
        return task

    def update(self, task_id, **changes):
        tasks = self.all()
        task = next((t for t in tasks if t["task_id"] == task_id), None)
        if task is None:
            raise NotFoundError("Task not found.")
        if "title" in changes:
            task["title"] = required_text(changes["title"], "Title", 160)
        if "description" in changes:
            task["description"] = (changes["description"] or "").strip()
        if "assigned_to" in changes:
            assigned = changes["assigned_to"]
            if assigned:
                self.employee_service.get(assigned)
                task["assigned_to"] = validate_employee_id(assigned)
            else:
                task["assigned_to"] = None
        if "priority" in changes:
            task["priority"] = validate_priority(changes["priority"])
        if "deadline" in changes:
            task["deadline"] = validate_deadline(changes["deadline"])
        if "status" in changes:
            task["status"] = validate_status(changes["status"])
        task["updated_at"] = datetime.now(timezone.utc).isoformat()
        self.repository.save("tasks", tasks)
        return task

    def update_employee_status(self, task_id, employee_id, status):
        task = self.get(task_id)
        if task.get("assigned_to") != employee_id:
            raise AuthorizationError("You can update only tasks assigned to you.")
        return self.update(task_id, status=validate_status(status))

    def assigned_to(self, employee_id):
        return [t for t in self.all() if t.get("assigned_to") == employee_id]

    def dashboard(self):
        return self.reports.dashboard(self.employee_service.all(), self.all())

    def employee_reports(self):
        return self.reports.employee_summary(self.employee_service.all(), self.all())


class AuthService:
    def __init__(self, repository, employee_service):
        self.repository = repository
        self.employee_service = employee_service
        users = repository.load("users")
        if not any(u["username"] == "admin" for u in users):
            users.append({"username": "admin", "name": "Administrator", "role": "admin",
                          "password_hash": hash_password("Admin@123")})
            repository.save("users", users)

    def login(self, username, password, role):
        if role == "admin":
            user = next((u for u in self.repository.load("users") if u["username"] == username), None)
            if user is None or not verify_password(password, user["password_hash"]):
                raise AuthenticationError("Invalid admin username or password.")
            return {"id": "ADMIN", "username": user["username"], "name": user["name"], "role": "admin"}
        if role == "employee":
            return self.employee_service.authenticate(username, password)
        raise ValidationError("Choose a valid login role.")

    def change_password(self, user, current_password, new_password):
        validate_password(new_password)
        if user["role"] == "admin":
            users = self.repository.load("users")
            record = next(u for u in users if u["username"] == user["username"])
            if not verify_password(current_password, record["password_hash"]):
                raise AuthenticationError("Current password is incorrect.")
            record["password_hash"] = hash_password(new_password)
            self.repository.save("users", users)
        else:
            employee = self.employee_service.get(user["id"])
            if not verify_password(current_password, employee["password_hash"]):
                raise AuthenticationError("Current password is incorrect.")
            self.employee_service.update(user["id"], password=new_password)
