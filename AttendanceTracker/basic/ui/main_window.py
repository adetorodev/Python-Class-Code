"""
Main GUI window for the attendance tracker.

Built with PyQt6:
- Register employees
- Generate QR codes
- Scan QR codes with the webcam
- View today's attendance
"""

import os

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QMessageBox, QTabWidget, QHeaderView, QFileDialog,
)

from qrcode_generator import generate_qr
from qr_scanner import scan_qr, parse_payload


THEME = """
QMainWindow, QWidget { background-color: #0f172a; color: #f1f5f9; font-size: 13px; }
QLabel { background: transparent; }
QLabel#title { font-size: 20px; font-weight: bold; color: #6366f1; }
QLabel#section { font-size: 14px; font-weight: bold; color: #f59e0b; }
QLineEdit {
    background: #0b1120; color: #f1f5f9; border: 1px solid #334155;
    border-radius: 6px; padding: 7px;
}
QLineEdit:focus { border: 1px solid #6366f1; }
QPushButton {
    background: #6366f1; color: white; border: none; border-radius: 6px;
    padding: 8px 16px; font-weight: bold;
}
QPushButton:hover { background: #4f46e5; }
QPushButton#ghost {
    background: transparent; color: #6366f1; border: 1px solid #6366f1;
}
QPushButton#green { background: #22c55e; }
QTableWidget {
    background: #0b1120; border: 1px solid #334155; border-radius: 8px;
    gridline-color: #1e293b; color: #e2e8f0;
}
QHeaderView::section { background: #1e293b; color: #94a3b8; border: none; padding: 6px; }
QTabWidget::pane { border: none; }
QTabBar::tab { padding: 10px 20px; color: #94a3b8; }
QTabBar::tab:selected { color: #6366f1; border-bottom: 2px solid #6366f1; }
"""


class MainWindow(QMainWindow):
    """Attendance tracker main window."""

    def __init__(self, db, employee_service, attendance_service):
        super().__init__()
        self.db = db
        self.employee_service = employee_service
        self.attendance_service = attendance_service

        self.setWindowTitle("QR Attendance Tracker")
        self.resize(880, 620)
        self.setStyleSheet(THEME)

        self._build_ui()
        self.refresh_employee_table()
        self.load_table()

    # ----------------------------- UI -----------------------------

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)

        title = QLabel("📋 QR Attendance Tracker")
        title.setObjectName("title")
        root.addWidget(title)

        self.tabs = QTabWidget()
        root.addWidget(self.tabs)

        self.tabs.addTab(self._build_register_tab(), "Register Employee")
        self.tabs.addTab(self._build_attendance_tab(), "Attendance")
        self.tabs.addTab(self._build_employees_tab(), "Employees")

    def _build_register_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        section = QLabel("Register Employee")
        section.setObjectName("section")
        layout.addWidget(section)

        form = QGridLayout()
        fields = [
            ("Employee ID:", "EMP001"),
            ("First Name:", ""),
            ("Last Name:", ""),
            ("Department:", ""),
            ("Email:", ""),
        ]
        self.id_input = QLineEdit()
        self.id_input.setPlaceholderText("EMP001")
        self.first_input = QLineEdit()
        self.last_input = QLineEdit()
        self.dept_input = QLineEdit()
        self.email_input = QLineEdit()

        form.addWidget(QLabel("Employee ID:"), 0, 0)
        form.addWidget(self.id_input, 0, 1)
        form.addWidget(QLabel("First Name:"), 1, 0)
        form.addWidget(self.first_input, 1, 1)
        form.addWidget(QLabel("Last Name:"), 2, 0)
        form.addWidget(self.last_input, 2, 1)
        form.addWidget(QLabel("Department:"), 3, 0)
        form.addWidget(self.dept_input, 3, 1)
        form.addWidget(QLabel("Email:"), 4, 0)
        form.addWidget(self.email_input, 4, 1)
        layout.addLayout(form)

        row = QHBoxLayout()
        self.register_btn = QPushButton("Register Employee")
        self.register_btn.setObjectName("green")
        self.register_btn.clicked.connect(self.register_employee)
        self.qr_btn = QPushButton("Generate QR Code")
        self.qr_btn.clicked.connect(self.generate_qr_for_employee)
        self.save_btn = QPushButton("Save & Generate QR")
        self.save_btn.clicked.connect(self.register_and_generate)
        row.addWidget(self.register_btn)
        row.addWidget(self.qr_btn)
        row.addWidget(self.save_btn)
        layout.addLayout(row)

        self.qr_preview = QLabel()
        self.qr_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.qr_preview, 1)
        return page

    def _build_attendance_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        section = QLabel("Today's Attendance")
        section.setObjectName("section")
        layout.addWidget(section)

        self.scan_button = QPushButton("📷 Scan QR")
        self.scan_button.setObjectName("green")
        self.scan_button.clicked.connect(self.scan_attendance)
        layout.addWidget(self.scan_button)

        self.attendance_table = QTableWidget(0, 5)
        self.attendance_table.setHorizontalHeaderLabels(
            ["ID", "First Name", "Last Name", "Time", "Status"]
        )
        self.attendance_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.attendance_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        layout.addWidget(self.attendance_table)

        self.present_count = QLabel("Present today: 0")
        self.present_count.setObjectName("section")
        layout.addWidget(self.present_count)
        return page

    def _build_employees_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        section = QLabel("Registered Employees")
        section.setObjectName("section")
        layout.addWidget(section)

        self.employee_table = QTableWidget(0, 5)
        self.employee_table.setHorizontalHeaderLabels(
            ["Employee ID", "First Name", "Last Name", "Department", "Email"]
        )
        self.employee_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.employee_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        layout.addWidget(self.employee_table)
        return page

    # ----------------------------- actions -----------------------------

    def register_employee(self):
        employee_id = self.id_input.text().strip()
        first = self.first_input.text().strip()
        last = self.last_input.text().strip()
        dept = self.dept_input.text().strip()
        email = self.email_input.text().strip()

        if not employee_id:
            QMessageBox.warning(self, "Missing", "Employee ID is required.")
            return

        ok = self.employee_service.add_employee(employee_id, first, last, dept, email)
        if ok:
            QMessageBox.information(self, "Success", f"Employee {employee_id} registered.")
            self.refresh_employee_table()
        else:
            QMessageBox.warning(self, "Duplicate", "Employee ID already exists.")

    def generate_qr_for_employee(self):
        employee_id = self.id_input.text().strip()
        if not employee_id:
            QMessageBox.warning(self, "Missing", "Enter an Employee ID.")
            return

        first = self.first_input.text().strip()
        last = self.last_input.text().strip()
        name = f"{first} {last}".strip()

        path = generate_qr(employee_id, name, company="ABC Ltd")
        self.show_qr_preview(path)
        QMessageBox.information(self, "Success", f"QR saved to:\n{os.path.abspath(path)}")

    def register_and_generate(self):
        self.register_employee()
        self.generate_qr_for_employee()

    def show_qr_preview(self, path):
        pixmap = QPixmap(path)
        self.qr_preview.setPixmap(
            pixmap.scaled(180, 180, Qt.AspectRatioMode.KeepAspectRatio,
                          Qt.TransformationMode.SmoothTransformation)
        )

    def scan_attendance(self):
        """Scan a QR code and record attendance."""
        payload = scan_qr()

        if payload is None:
            QMessageBox.warning(self, "Failed", "No QR code detected.")
            return

        if isinstance(payload, dict):
            employee_id = payload.get("employee_id")
        else:
            employee_id = parse_payload(payload)
            if isinstance(employee_id, dict):
                employee_id = employee_id.get("employee_id")

        if not employee_id:
            QMessageBox.warning(self, "Failed", "QR payload has no employee ID.")
            return

        employee = self.employee_service.get_employee(employee_id)
        if not employee:
            QMessageBox.warning(self, "Unknown", f"Employee {employee_id} is not registered.")
            return

        status = self.attendance_service.mark_attendance(employee_id)

        if status == "recorded":
            QMessageBox.information(self, "Success", "Attendance recorded.")
        elif status == "duplicate":
            QMessageBox.information(self, "Duplicate", "Attendance already recorded today.")
        elif status == "not_found":
            QMessageBox.warning(self, "Unknown", "Employee not found.")

        self.load_table()

    # ----------------------------- tables -----------------------------

    def load_table(self):
        rows = self.attendance_service.todays_attendance()
        self.attendance_table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            values = [
                row["employee_id"],
                row["first_name"],
                row["last_name"],
                row["attendance_time"],
                row["status"],
            ]
            for c, value in enumerate(values):
                self.attendance_table.setItem(r, c, QTableWidgetItem(str(value or "")))
        self.present_count.setText(f"Present today: {self.attendance_service.count_today()}")

    def refresh_employee_table(self):
        rows = self.employee_service.all_employees()
        self.employee_table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            values = [
                row["employee_id"],
                row["first_name"],
                row["last_name"],
                row["department"],
                row["email"],
            ]
            for c, value in enumerate(values):
                self.employee_table.setItem(r, c, QTableWidgetItem(str(value or "")))