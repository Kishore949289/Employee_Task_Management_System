"""Explicit demonstrations of the Python concepts required by the brief."""
from abc import ABC, abstractmethod
from functools import wraps
from queue import Queue
from time import perf_counter
import re

def data_structure_examples():
    names = ["Asha", "Ravi"]                         # list
    statuses = ("Pending", "In Progress", "Completed")  # tuple
    priorities = {"Low", "Medium", "High"}          # set
    employee = {"id": "EMP0001", "name": "Asha"}    # dictionary
    reports = {"EMP0001": {"completed": 2, "pending": 1}}  # nested dictionary
    stack = []
    stack.append("first"); stack.append("second")
    stack_value = stack.pop()                        # LIFO
    queue = Queue()
    queue.put("first"); queue.put("second")
    queue_value = queue.get()                        # FIFO
    return names, statuses, priorities, employee, reports, stack_value, queue_value

def operator_examples():
    total = 5 + 3                                    # arithmetic
    compared = total > 5                            # comparison
    allowed = compared and total == 8               # logical
    total += 2                                      # assignment
    member = "Completed" in ("Pending", "Completed")# membership
    absent = None
    is_absent = absent is None                      # identity
    permission_bits = 0b101
    can_read = bool(permission_bits & 0b001)         # bitwise
    return total, allowed, member, is_absent, can_read

def greet(name, greeting="Hello"):                   # default / positional / keyword
    return f"{greeting}, {name}"

def add_all(*args):
    return sum(args)

def employee_data(**kwargs):
    return kwargs

def factorial_recursive(n):
    if n < 0:
        raise ValueError("Number cannot be negative.")
    if n in (0, 1):
        return 1
    return n * factorial_recursive(n - 1)

sort_by_name = lambda record: record["name"].lower()

class Person:
    category = "Human"
    def __init__(self, name):
        self.name = name
    def describe(self):
        return f"Person: {self.name}"
    @classmethod
    def get_category(cls):
        return cls.category
    @staticmethod
    def is_adult(age):
        return age >= 18

class Employee(Person):
    def __init__(self, name, employee_id):
        super().__init__(name)
        self.employee_id = employee_id
    def describe(self):                              # override / polymorphism
        return f"Employee: {self.name} ({self.employee_id})"

class Manager(Employee):                             # multilevel inheritance
    pass

class Intern(Person):                                # hierarchical inheritance
    pass

class Profile:
    def __init__(self, department):
        self.department = department

class EmployeeProfile:
    def __init__(self, name, department):            # composition
        self.name = name
        self.profile = Profile(department)

class Notifier(ABC):                                 # abstraction
    @abstractmethod
    def send(self, message):
        raise NotImplementedError

class ConsoleNotifier(Notifier):
    def send(self, message):
        return f"Notification: {message}"

class SecretExample:                                 # encapsulation
    def __init__(self):
        self.__secret = "hidden"
    def reveal(self):
        return self.__secret

def timed(function):                                 # decorator
    @wraps(function)
    def wrapper(*args, **kwargs):
        start = perf_counter()
        try:
            return function(*args, **kwargs)
        finally:
            _elapsed = perf_counter() - start
    return wrapper

@timed
def sample_work(value):
    return value * 2

def employee_id_generator(limit=3):                  # generator
    for number in range(1, limit + 1):
        yield f"EMP{number:04d}"

class Countdown:                                     # iterator protocol
    def __init__(self, start):
        self.current = start
    def __iter__(self):
        return self
    def __next__(self):
        if self.current <= 0:
            raise StopIteration
        value = self.current
        self.current -= 1
        return value

def valid_employee_id(value):                        # regular expression
    return re.fullmatch(r"EMP\d{4,}", value) is not None
