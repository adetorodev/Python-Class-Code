"""
Employee service.

Registers employees and looks them up in the database.
"""


class EmployeeService:
    """Handles all employee related operations."""

    def __init__(self, db):
        self.db = db

    def add_employee(self, employee_id, first_name, last_name, department, email):
        """
        Register a new employee.

        Returns True if created, False if the employee ID already exists.
        """
        existing = self.db.query_one(
            "SELECT id FROM employees WHERE employee_id = ?", (employee_id,)
        )
        if existing:
            return False

        self.db.execute(
            """
            INSERT INTO employees
            (employee_id, first_name, last_name, department, email)
            VALUES (?, ?, ?, ?, ?)
            """,
            (employee_id, first_name, last_name, department, email),
        )
        return True

    def get_employee(self, employee_id):
        return self.db.query_one(
            "SELECT * FROM employees WHERE employee_id = ?", (employee_id,)
        )

    def all_employees(self):
        return self.db.query("SELECT * FROM employees ORDER BY employee_id")

    def count_employees(self):
        row = self.db.query_one("SELECT COUNT(*) AS c FROM employees")
        return row["c"] if row else 0