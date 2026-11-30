from dataclasses import dataclass, asdict
from datetime import datetime, timezone

@dataclass
class Employee:
    employee_id: str
    name: str
    email: str
    department: str
    role: str = "Employee"
    password_hash: str = ""
    created_at: str = ""

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now(timezone.utc).isoformat()

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        return cls(**data)

@dataclass
class Task:
    task_id: str
    title: str
    description: str
    assigned_to: str | None
    priority: str
    deadline: str
    status: str = "Pending"
    created_at: str = ""
    updated_at: str = ""

    def __post_init__(self):
        now = datetime.now(timezone.utc).isoformat()
        self.created_at = self.created_at or now
        self.updated_at = self.updated_at or now

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        return cls(**data)
