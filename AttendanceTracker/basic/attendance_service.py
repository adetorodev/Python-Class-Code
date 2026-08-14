"""
Attendance service.

Records attendance for scanned employees and prevents duplicate
check-ins for the same day.
"""

import datetime


class AttendanceService:
    """Handles all attendance related operations."""

    def __init__(self, db):
        self.db = db

    def mark_attendance(self, employee_id):
        """
        Record attendance for an employee.

        Returns a status string:
        - "recorded"   -> attendance saved
        - "duplicate"  -> already recorded today
        - "not_found"  -> employee does not exist
        """
        employee = self.db.query_one(
            "SELECT id FROM employees WHERE employee_id = ?", (employee_id,)
        )
        if not employee:
            return "not_found"

        today = datetime.date.today().isoformat()

        # Prevent duplicate attendance for the same day
        exists = self.db.query_one(
            """
            SELECT id
            FROM attendance
            WHERE employee_id = ?
            AND attendance_date = ?
            """,
            (employee_id, today),
        )

        if exists:
            return "duplicate"

        time_now = datetime.datetime.now().strftime("%H:%M:%S")

        self.db.execute(
            """
            INSERT INTO attendance
            (
                employee_id,
                attendance_date,
                attendance_time,
                status
            )
            VALUES (?, ?, ?, ?)
            """,
            (employee_id, today, time_now, "Present"),
        )
        return "recorded"

    def todays_attendance(self, date=None):
        date = date or datetime.date.today().isoformat()
        return self.db.query(
            """
            SELECT a.employee_id,
                   e.first_name,
                   e.last_name,
                   e.department,
                   a.attendance_time,
                   a.status
            FROM attendance a
            JOIN employees e ON e.employee_id = a.employee_id
            WHERE a.attendance_date = ?
            ORDER BY a.attendance_time
            """,
            (date,),
        )

    def all_attendance(self):
        return self.db.query(
            """
            SELECT a.employee_id,
                   e.first_name,
                   e.last_name,
                   e.department,
                   a.attendance_date,
                   a.attendance_time,
                   a.status
            FROM attendance a
            JOIN employees e ON e.employee_id = a.employee_id
            ORDER BY a.attendance_date DESC, a.attendance_time DESC
            """
        )

    def count_today(self, date=None):
        date = date or datetime.date.today().isoformat()
        row = self.db.query_one(
            "SELECT COUNT(*) AS c FROM attendance WHERE attendance_date = ?",
            (date,),
        )
        return row["c"] if row else 0