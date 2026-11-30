from datetime import date

class ReportGenerator:
    def employee_summary(self, employees, tasks):
        report = {
            e["employee_id"]: {
                "employee": e["name"], "total": 0, "completed": 0,
                "pending": 0, "in_progress": 0, "overdue": 0,
                "completion_percentage": 0.0, "tasks": []
            } for e in employees
        }
        for task in tasks:
            employee_id = task.get("assigned_to")
            if employee_id not in report:
                continue
            item = report[employee_id]
            item["total"] += 1
            item["tasks"].append(task)
            if task["status"] == "Completed":
                item["completed"] += 1
            elif task["status"] == "In Progress":
                item["in_progress"] += 1
            else:
                item["pending"] += 1
            if task["status"] != "Completed" and date.fromisoformat(task["deadline"]) < date.today():
                item["overdue"] += 1
        for item in report.values():
            if item["total"]:
                item["completion_percentage"] = round(item["completed"] / item["total"] * 100, 1)
        return report

    def dashboard(self, employees, tasks):
        total = len(tasks)
        completed = sum(t["status"] == "Completed" for t in tasks)
        pending = sum(t["status"] == "Pending" for t in tasks)
        in_progress = sum(t["status"] == "In Progress" for t in tasks)
        overdue = sum(t["status"] != "Completed" and date.fromisoformat(t["deadline"]) < date.today() for t in tasks)
        return {
            "employees": len(employees), "total_tasks": total, "completed": completed,
            "pending": pending, "in_progress": in_progress, "overdue": overdue,
            "completion_percentage": round(completed / total * 100, 1) if total else 0.0
        }
