"""Shared SQLite database module for the ToDoList app (terminal + GUI versions)."""
import os
import sqlite3
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "todos.db")


def get_connection():
    return sqlite3.connect(DB_FILE)


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                priority TEXT NOT NULL DEFAULT 'Medium'
                    CHECK (priority IN ('Low', 'Medium', 'High')),
                status INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                completed_at TEXT
            )
        """)


def add_task(title, description="", priority="Medium"):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO tasks (title, description, priority, created_at) VALUES (?, ?, ?, ?)",
            (title, description, priority, now),
        )
        return cursor.lastrowid


def get_task(task_id):
    with get_connection() as conn:
        return conn.execute(
            "SELECT id, title, description, priority, status, created_at, completed_at "
            "FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()


def get_tasks(status=None, search=None):
    query = "SELECT id, title, description, priority, status, created_at, completed_at FROM tasks"
    conditions = []
    params = []

    if status is not None:
        conditions.append("status = ?")
        params.append(status)
    if search:
        conditions.append("(title LIKE ? OR description LIKE ?)")
        params.extend([f"%{search}%", f"%{search}%"])

    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY status ASC, CASE priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END, created_at DESC"

    with get_connection() as conn:
        return conn.execute(query, params).fetchall()


def update_task(task_id, title, description, priority):
    with get_connection() as conn:
        conn.execute(
            "UPDATE tasks SET title = ?, description = ?, priority = ? WHERE id = ?",
            (title, description, priority, task_id),
        )


def toggle_task(task_id):
    task = get_task(task_id)
    if not task:
        return
    new_status = 0 if task[4] else 1
    completed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S") if new_status else None
    with get_connection() as conn:
        conn.execute(
            "UPDATE tasks SET status = ?, completed_at = ? WHERE id = ?",
            (new_status, completed_at, task_id),
        )


def delete_task(task_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))


def get_stats():
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        done = conn.execute("SELECT COUNT(*) FROM tasks WHERE status = 1").fetchone()[0]
    return {"total": total, "done": done, "pending": total - done}
