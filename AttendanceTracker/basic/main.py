"""
QR Code Attendance System - entry point.

Registers employees, generates QR codes, scans them with a webcam
and records attendance in an SQLite database.
"""

import sys

from PyQt6.QtWidgets import QApplication

from database import Database
from employee_service import EmployeeService
from attendance_service import AttendanceService
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("QR Attendance Tracker")

    db = Database()

    employee_service = EmployeeService(db)
    attendance_service = AttendanceService(db)

    window = MainWindow(db, employee_service, attendance_service)
    window.show()

    exit_code = app.exec()
    db.close()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()