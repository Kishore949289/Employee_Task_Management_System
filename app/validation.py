import re
from datetime import date
from .errors import ValidationError

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
EMPLOYEE_ID_RE = re.compile(r"^EMP\d{4,}$")
PRIORITIES = ("Low", "Medium", "High")
STATUSES = ("Pending", "In Progress", "Completed")

def required_text(value, field, max_length=120):
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{field} is required.")
    value = value.strip()
    if len(value) > max_length:
        raise ValidationError(f"{field} must be {max_length} characters or fewer.")
    return value

def validate_email(value):
    value = required_text(value, "Email", 160).lower()
    if not EMAIL_RE.fullmatch(value):
        raise ValidationError("Enter a valid email address.")
    return value

def validate_employee_id(value):
    value = required_text(value, "Employee ID", 20).upper()
    if not EMPLOYEE_ID_RE.fullmatch(value):
        raise ValidationError("Employee ID must look like EMP0001.")
    return value

def validate_priority(value):
    if value not in PRIORITIES:
        raise ValidationError("Priority must be Low, Medium or High.")
    return value

def validate_status(value):
    if value not in STATUSES:
        raise ValidationError("Status must be Pending, In Progress or Completed.")
    return value

def validate_deadline(value):
    value = required_text(value, "Deadline", 10)
    try:
        date.fromisoformat(value)
    except ValueError as exc:
        raise ValidationError("Deadline must use YYYY-MM-DD format.") from exc
    return value

def validate_password(value):
    if not isinstance(value, str) or len(value) < 8:
        raise ValidationError("Password must contain at least 8 characters.")
    return value
