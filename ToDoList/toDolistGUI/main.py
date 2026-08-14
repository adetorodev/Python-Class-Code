#!/usr/bin/env python3
"""ToDoList — GUI version. A beautiful, colorful task manager built with PySide6 + SQLite."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from database import (
    add_task,
    delete_task,
    get_stats,
    get_tasks,
    init_db,
    toggle_task,
    update_task,
)

COLORS = {
    "bg": "#1e1e2e",
    "panel": "#2a2a3d",
    "panel2": "#34344c",
    "accent": "#cba6f7",
    "accent_dark": "#7f5af0",
    "text": "#cdd6f4",
    "muted": "#7f849c",
    "green": "#a6e3a1",
    "red": "#f38ba8",
    "yellow": "#f9e2af",
    "cyan": "#94e2d5",
    "border": "#3d3d58",
}

STYLESHEET = f"""
QMainWindow, QWidget {{
    background-color: {COLORS['bg']};
    color: {COLORS['text']};
    font-family: "Segoe UI", sans-serif;
    font-size: 14px;
}}
QLabel#title {{
    font-size: 26px;
    font-weight: 800;
    color: {COLORS['accent']};
}}
QLabel#stats {{
    font-size: 13px;
    color: {COLORS['muted']};
}}
QListWidget {{
    background-color: {COLORS['panel']};
    border: 1px solid {COLORS['border']};
    border-radius: 10px;
    padding: 6px;
    outline: none;
}}
QListWidget::item {{
    border-radius: 8px;
    padding: 8px;
    margin: 3px;
    background-color: {COLORS['panel2']};
}}
QListWidget::item:selected {{
    background-color: {COLORS['accent_dark']};
    color: white;
}}
QLineEdit, QTextEdit, QComboBox {{
    background-color: {COLORS['panel']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    padding: 8px;
    selection-background-color: {COLORS['accent_dark']};
}}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus {{
    border: 1px solid {COLORS['accent']};
}}
QPushButton {{
    background-color: {COLORS['accent_dark']};
    color: white;
    border: none;
    border-radius: 8px;
    padding: 9px 16px;
    font-weight: 600;
}}
QPushButton:hover {{ background-color: {COLORS['accent']}; }}
QPushButton:pressed {{ background-color: #6a4bd0; }}
QPushButton#danger {{ background-color: #b53b5c; }}
QPushButton#danger:hover {{ background-color: {COLORS['red']}; }}
QPushButton#ghost {{
    background-color: transparent;
    border: 1px solid {COLORS['border']};
    color: {COLORS['text']};
}}
QPushButton#ghost:hover {{ background-color: {COLORS['panel2']}; }}
QScrollBar:vertical {{
    background: {COLORS['panel']};
    width: 10px;
}}
QScrollBar::handle:vertical {{
    background: {COLORS['accent_dark']};
    border-radius: 5px;
    min-height: 30px;
}}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}
QDialog {{
    background-color: {COLORS['bg']};
}}
QLabel#dialog_title {{
    font-size: 18px;
    font-weight: 700;
    color: {COLORS['accent']};
}}
"""

PRIORITY_STYLE = {
    "High": ("color: #ffffff; background-color: #f38ba8; border-radius: 8px;"
             " padding: 2px 10px; font-weight: 700;"),
    "Medium": ("color: #ffffff; background-color: #f9e2af; border-radius: 8px;"
               " padding: 2px 10px; font-weight: 700;"),
    "Low": ("color: #ffffff; background-color: #a6e3a1; border-radius: 8px;"
            " padding: 2px 10px; font-weight: 700;"),
}


class TaskDialog(QDialog):
    """Reusable dialog for adding/editing a task."""

    def __init__(self, parent=None, task=None):
        super().__init__(parent)
        self.task = task
        self.setWindowTitle("Edit Task" if task else "New Task")
        self.setMinimumWidth(420)

        layout = QVBoxLayout(self)
        title = QLabel("Edit Task" if task else "New Task")
        title.setObjectName("dialog_title")
        layout.addWidget(title)

        form = QFormLayout()
        self.title_input = QLineEdit(task[1] if task else "")
        self.title_input.setPlaceholderText("What needs to be done?")
        self.desc_input = QTextEdit(task[2] if task else "")
        self.desc_input.setPlaceholderText("Optional description...")
        self.desc_input.setFixedHeight(80)
        self.priority_input = QComboBox()
        self.priority_input.addItems(["Low", "Medium", "High"])
        if task:
            self.priority_input.setCurrentText(task[3])

        form.addRow("Title:", self.title_input)
        form.addRow("Description:", self.desc_input)
        form.addRow("Priority:", self.priority_input)
        layout.addLayout(form)

        buttons = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("ghost")
        cancel_btn.clicked.connect(self.reject)
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.accept)
        buttons.addWidget(cancel_btn)
        buttons.addWidget(save_btn)
        layout.addLayout(buttons)

    def values(self):
        title = self.title_input.text().strip()
        description = self.desc_input.toPlainText().strip()
        priority = self.priority_input.currentText()
        return title, description, priority


class TodoWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ToDoList — PySide6")
        self.resize(560, 640)
        self.setMinimumSize(480, 520)

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(14)

        header = QLabel("📝  My ToDo List")
        header.setObjectName("title")
        root.addWidget(header)

        self.stats_label = QLabel()
        self.stats_label.setObjectName("stats")
        root.addWidget(self.stats_label)

        search_row = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍  Search tasks...")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.textChanged.connect(self.refresh)
        search_row.addWidget(self.search_input)

        self.filter_input = QComboBox()
        self.filter_input.addItems(["All", "Pending", "Completed"])
        self.filter_input.currentIndexChanged.connect(self.refresh)
        search_row.addWidget(self.filter_input)
        root.addLayout(search_row)

        self.task_list = QListWidget()
        self.task_list.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self.task_list.itemChanged.connect(self.on_item_changed)
        root.addWidget(self.task_list, stretch=1)

        buttons = QHBoxLayout()
        add_btn = QPushButton("＋ Add Task")
        add_btn.clicked.connect(self.add_task)
        edit_btn = QPushButton("✎ Edit")
        edit_btn.clicked.connect(self.edit_task)
        delete_btn = QPushButton("🗑  Delete")
        delete_btn.setObjectName("danger")
        delete_btn.clicked.connect(self.delete_task)
        buttons.addWidget(add_btn)
        buttons.addWidget(edit_btn)
        buttons.addWidget(delete_btn)
        root.addLayout(buttons)

        self.refresh()

    def refresh(self):
        self.task_list.blockSignals(True)
        self.task_list.clear()

        filter_text = self.filter_input.currentText()
        status = None
        if filter_text == "Pending":
            status = 0
        elif filter_text == "Completed":
            status = 1

        search = self.search_input.text().strip() or None
        tasks = get_tasks(status=status, search=search)

        for task in tasks:
            task_id, title, description, priority, done, created, _ = task
            widget = QWidget()
            row = QHBoxLayout(widget)
            row.setContentsMargins(8, 4, 8, 4)
            row.setSpacing(10)

            checkbox = QCheckBox()
            checkbox.setChecked(bool(done))
            checkbox.setProperty("task_id", task_id)
            row.addWidget(checkbox)

            text_col = QVBoxLayout()
            text_col.setSpacing(2)
            title_label = QLabel(title)
            title_label.setStyleSheet(
                "font-size: 15px; font-weight: 600; color: "
                f"{'#7f849c' if done else '#cdd6f4'};"
                + ("text-decoration: line-through;" if done else "")
            )
            text_col.addWidget(title_label)
            if description:
                desc_label = QLabel(description)
                desc_label.setStyleSheet(f"font-size: 12px; color: {COLORS['muted']};")
                desc_label.setWordWrap(True)
                text_col.addWidget(desc_label)
            info_label = QLabel(created)
            info_label.setStyleSheet(f"font-size: 11px; color: {COLORS['muted']};")
            text_col.addWidget(info_label)
            row.addLayout(text_col, stretch=1)

            badge = QLabel(priority)
            badge.setStyleSheet(PRIORITY_STYLE[priority])
            row.addWidget(badge, alignment=Qt.AlignmentFlag.AlignTop)

            item = QListWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, task_id)
            item.setSizeHint(widget.sizeHint())
            self.task_list.addItem(item)
            self.task_list.setItemWidget(item, widget)

        self.task_list.blockSignals(False)
        stats = get_stats()
        self.stats_label.setText(
            f"Total: {stats['total']}   ✅ Done: {stats['done']}   "
            f"⏳ Pending: {stats['pending']}"
        )

    def current_task_id(self):
        item = self.task_list.currentItem()
        if item is None:
            return None
        return item.data(Qt.ItemDataRole.UserRole)

    def on_item_changed(self, item):
        task_id = item.data(Qt.ItemDataRole.UserRole)
        widget = self.task_list.itemWidget(item)
        checkbox = widget.findChild(QCheckBox)
        if checkbox and checkbox.property("task_id") == task_id:
            toggle_task(task_id)
            self.refresh()

    def add_task(self):
        dialog = TaskDialog(self)
        if dialog.exec():
            title, description, priority = dialog.values()
            if not title:
                QMessageBox.warning(self, "Missing Title", "Please enter a task title.")
                return
            add_task(title, description, priority)
            self.refresh()

    def edit_task(self):
        task_id = self.current_task_id()
        if task_id is None:
            QMessageBox.information(self, "No Selection", "Select a task to edit first.")
            return
        task = get_task_row(task_id)
        if not task:
            return
        dialog = TaskDialog(self, task)
        if dialog.exec():
            title, description, priority = dialog.values()
            if not title:
                QMessageBox.warning(self, "Missing Title", "Please enter a task title.")
                return
            update_task(task_id, title, description, priority)
            self.refresh()

    def delete_task(self):
        task_id = self.current_task_id()
        if task_id is None:
            QMessageBox.information(self, "No Selection", "Select a task to delete first.")
            return
        confirm = QMessageBox.question(
            self, "Delete Task", "Delete this task?", QMessageBox.StandardButton.Yes,
            QMessageBox.StandardButton.No,
        )
        if confirm == QMessageBox.StandardButton.Yes:
            delete_task(task_id)
            self.refresh()


def get_task_row(task_id):
    import sqlite3
    from database import DB_FILE
    with sqlite3.connect(DB_FILE) as conn:
        return conn.execute(
            "SELECT id, title, description, priority, status, created_at, completed_at "
            "FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()


def main():
    init_db()
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLESHEET)
    window = TodoWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
