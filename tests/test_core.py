import tempfile
import unittest
from pathlib import Path
from app.storage import JsonRepository
from app.services import EmployeeService, TaskService
from app.errors import ValidationError

class CoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.repo = JsonRepository(Path(self.temp.name))
        self.employees = EmployeeService(self.repo)
        self.tasks = TaskService(self.repo, self.employees)

    def tearDown(self):
        self.temp.cleanup()

    def test_employee_id_generation(self):
        employee = self.employees.create("Asha", "asha@example.com", "Engineering")
        self.assertEqual(employee["employee_id"], "EMP0001")

    def test_task_create_and_update(self):
        employee = self.employees.create("Asha", "asha@example.com", "Engineering")
        task = self.tasks.create("Build UI", "", employee["employee_id"], "High", "2030-01-01")
        self.assertEqual(self.tasks.update(task["task_id"], status="Completed")["status"], "Completed")

    def test_invalid_priority(self):
        with self.assertRaises(ValidationError):
            self.tasks.create("Task", "", None, "Urgent", "2030-01-01")

    def test_persistence(self):
        self.employees.create("Asha", "asha@example.com", "Engineering")
        self.assertEqual(len(JsonRepository(Path(self.temp.name)).load("employees")), 1)

if __name__ == "__main__":
    unittest.main()
