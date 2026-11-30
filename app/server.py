import json
import logging
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs, unquote
from .auth import SessionManager
from .errors import AppError, NotFoundError, ValidationError
from .services import EmployeeService, TaskService, AuthService
from .storage import JsonRepository

BASE = Path(__file__).resolve().parent.parent
FRONTEND = BASE / "frontend"
DATA = BASE / "data"
logging.basicConfig(filename=BASE / "app.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("taskflow")

class Application:
    def __init__(self):
        self.repository = JsonRepository(DATA)
        self.employees = EmployeeService(self.repository)
        self.tasks = TaskService(self.repository, self.employees)
        self.auth = AuthService(self.repository, self.employees)
        self.sessions = SessionManager()

APP = Application()

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        logger.info("%s - %s", self.address_string(), fmt % args)

    def send_json(self, data, status=200):
        raw = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def body(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length > 1000000:
            raise ValidationError("Request body is too large.")
        if not length:
            return {}
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise ValidationError("Request body must be valid JSON.") from exc

    def token(self):
        auth = self.headers.get("Authorization", "")
        return auth[7:] if auth.startswith("Bearer ") else None

    def user(self, role=None):
        return APP.sessions.require(self.token(), role)

    def respond_errors(self, exc):
        if isinstance(exc, AppError):
            self.send_json({"error": str(exc)}, exc.status_code)
        else:
            logger.exception("Request failed")
            self.send_json({"error": str(exc)}, 500)

    def do_GET(self):
        try:
            path = unquote(urlparse(self.path).path)
            query = parse_qs(urlparse(self.path).query)
            if not path.startswith("/api/"):
                self.static(path)
            elif path == "/api/me":
                user = self.user()
                if user["role"] == "employee":
                    emp = APP.employees.get(user["id"])
                    user = {k: emp[k] for k in ("employee_id", "name", "email", "department")}
                    user["role"] = "employee"
                self.send_json({"user": user})
            elif path == "/api/employees":
                self.user("admin")
                records = APP.employees.search(query.get("search", [""])[0])
                self.send_json({"employees": [{k:v for k,v in e.items() if k != "password_hash"} for e in records]})
            elif path.startswith("/api/employees/"):
                self.user("admin")
                e = APP.employees.get(path.rsplit("/",1)[-1])
                self.send_json({"employee": {k:v for k,v in e.items() if k != "password_hash"}})
            elif path == "/api/tasks":
                u = self.user()
                records = APP.tasks.all() if u["role"] == "admin" else APP.tasks.assigned_to(u["id"])
                self.send_json({"tasks": records})
            elif path == "/api/dashboard":
                self.user("admin")
                self.send_json({"dashboard": APP.tasks.dashboard()})
            elif path == "/api/reports":
                self.user("admin")
                self.send_json({"reports": APP.tasks.employee_reports()})
            elif path == "/api/my/completed":
                u = self.user("employee")
                self.send_json({"tasks": [t for t in APP.tasks.assigned_to(u["id"]) if t["status"] == "Completed"]})
            else:
                raise NotFoundError("Endpoint not found.")
        except Exception as exc:
            self.respond_errors(exc)

    def do_POST(self):
        try:
            path, data = unquote(urlparse(self.path).path), self.body()
            if path == "/api/login":
                user = APP.auth.login(data.get("username",""), data.get("password",""), data.get("role"))
                self.send_json({"token": APP.sessions.create(user), "user": user})
            elif path == "/api/logout":
                APP.sessions.remove(self.token())
                self.send_json({"message": "Logged out."})
            elif path == "/api/employees":
                self.user("admin")
                e = APP.employees.create(data.get("name"), data.get("email"), data.get("department"), data.get("password") or "Welcome@123")
                self.send_json({"employee": {k:v for k,v in e.items() if k != "password_hash"}, "initial_password": "Welcome@123"}, 201)
            elif path == "/api/tasks":
                self.user("admin")
                t = APP.tasks.create(data.get("title"), data.get("description",""), data.get("assigned_to") or None, data.get("priority"), data.get("deadline"))
                self.send_json({"task": t}, 201)
            elif path == "/api/change-password":
                APP.auth.change_password(self.user(), data.get("current_password",""), data.get("new_password",""))
                self.send_json({"message": "Password updated."})
            else:
                raise NotFoundError("Endpoint not found.")
        except Exception as exc:
            self.respond_errors(exc)

    def do_PUT(self):
        try:
            path, data = unquote(urlparse(self.path).path), self.body()
            if path.startswith("/api/employees/"):
                self.user("admin")
                e = APP.employees.update(path.rsplit("/",1)[-1], **data)
                self.send_json({"employee": {k:v for k,v in e.items() if k != "password_hash"}})
            elif path.startswith("/api/tasks/"):
                u = self.user()
                task_id = path.rsplit("/",1)[-1]
                t = APP.tasks.update(task_id, **data) if u["role"] == "admin" else APP.tasks.update_employee_status(task_id, u["id"], data.get("status"))
                self.send_json({"task": t})
            else:
                raise NotFoundError("Endpoint not found.")
        except Exception as exc:
            self.respond_errors(exc)

    def do_DELETE(self):
        try:
            path = unquote(urlparse(self.path).path)
            if path.startswith("/api/employees/"):
                self.user("admin")
                APP.employees.delete(path.rsplit("/",1)[-1])
                self.send_json({"message": "Employee deleted; tasks are now unassigned."})
            elif path.startswith("/api/tasks/"):
                self.user("admin")
                task_id = path.rsplit("/",1)[-1]
                records = APP.tasks.all()
                new_records = [t for t in records if t["task_id"] != task_id]
                if len(records) == len(new_records):
                    raise NotFoundError("Task not found.")
                APP.repository.save("tasks", new_records)
                self.send_json({"message": "Task deleted."})
            else:
                raise NotFoundError("Endpoint not found.")
        except Exception as exc:
            self.respond_errors(exc)

    def static(self, path):
        if path == "/":
            path = "/index.html"
        target = (FRONTEND / path.lstrip("/")).resolve()
        if FRONTEND.resolve() not in target.parents or not target.is_file():
            raise NotFoundError("File not found.")
        raw = target.read_bytes()
        kind = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", kind + ("; charset=utf-8" if kind.startswith("text/") or "javascript" in kind else ""))
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

def run_server(host="127.0.0.1", port=8000):
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"TaskFlow running: http://{host}:{port}")
    print("Admin login: admin / Admin@123")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()
