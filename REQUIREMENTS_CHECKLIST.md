# Requirement-by-requirement checklist

This checklist follows the supplied Employee Task Management System project brief.

## Functional requirements
### Employee management
- [x] Register employees — Admin > Employees > Add employee
- [x] Generate unique IDs — EMP0001, EMP0002, ...
- [x] View all employees
- [x] Search by ID or name
- [x] Update employee details
- [x] Delete employee records; related tasks are left unassigned

### Task management
- [x] Create tasks
- [x] Assign tasks to employees
- [x] Low / Medium / High priority
- [x] Set deadlines
- [x] Pending / In Progress / Completed statuses
- [x] View all tasks
- [x] Employee-wise assigned tasks

### Task tracking
- [x] Completed and pending counts
- [x] Overdue task identification
- [x] Completion percentage
- [x] Employee-wise task reports

### User management
- [x] Admin login
- [x] Employee login
- [x] Employee can view assigned tasks
- [x] Employee can update own task status
- [x] Role-based authorization on API endpoints

## Mandatory Python concepts
### Data structures
- [x] List — service collections
- [x] Tuple — fixed status/priority choices and demo
- [x] Set — unique values demo
- [x] Dictionary — records and API payloads
- [x] Nested dictionary — employee reports
- [x] Stack — LIFO demo in `app/concepts_demo.py`
- [x] Queue — FIFO demo in `app/concepts_demo.py`

### Operators
- [x] Arithmetic — report counts and percentages
- [x] Comparison — validation and filters
- [x] Logical — access and validation conditions
- [x] Assignment — updates and counters
- [x] Membership — status and role checks
- [x] Identity — `is None` checks
- [x] Bitwise — permission mask demo

### Functions
- [x] User-defined functions
- [x] Positional and keyword arguments
- [x] Default arguments
- [x] `*args` and `**kwargs`
- [x] Lambda functions
- [x] Recursive functions

### OOP
- [x] Classes and objects
- [x] Constructors
- [x] Instance and class variables
- [x] Instance, class and static methods
- [x] Encapsulation
- [x] Inheritance
- [x] Multilevel and hierarchical inheritance
- [x] Polymorphism
- [x] Method overriding
- [x] Abstraction
- [x] `super()`
- [x] MRO
- [x] Composition

### File handling
- [x] Create, read, write and append
- [x] Employee and task records
- [x] Persistent records after restart

### Exception handling
- [x] try / except / else / finally
- [x] Multiple exception handling
- [x] raise
- [x] Invalid employee IDs, input and file errors

### Additional concepts
- [x] Decorators
- [x] Generators
- [x] Iterators
- [x] Regular expressions
- [x] Logging

## Expected application menus
- [x] Main: Admin Login, Employee Login, Exit/logout
- [x] Admin: Register/View employees, Create/Assign/View/Update tasks, Reports, Logout
- [x] Employee: Profile, Assigned tasks, Update status, Completed tasks, Logout

## Completion criteria
- [x] Employee registration and management
- [x] Task assignment and status updates
- [x] Admin progress tracking
- [x] Reports
- [x] Permanent JSON storage
- [x] Mandatory concepts implemented or explicitly demonstrated

## Implementation note
The backend is Core Python using only the standard library. HTML/CSS/JavaScript provides the browser frontend, served by Python's built-in HTTP server.
