"""
Database layer for the attendance tracker.

Creates and manages the SQLite database with two tables:

- employees
- attendance
"""

import sqlite3


DB_FILE = "attendance.db"


class Database:
    """Owns the SQLite connection and schema."""

    SCHEMA = """
    CREATE TABLE IF NOT EXISTS employees
    (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id TEXT UNIQUE,
        first_name TEXT,
        last_name TEXT,
        department TEXT,
        email TEXT
    );

    CREATE TABLE IF NOT EXISTS attendance
    (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id TEXT,
        attendance_date TEXT,
        attendance_time TEXT,
        status TEXT,
        FOREIGN KEY(employee_id)
            REFERENCES employees(employee_id)
    );
    """

    def __init__(self, db_file=DB_FILE):
        self.db_file = db_file
        self.conn = sqlite3.connect(db_file)
        self.conn.row_factory = sqlite3.Row
        self._create_schema()

    def _create_schema(self):
        self.conn.executescript(self.SCHEMA)
        self.conn.commit()

    def execute(self, sql, params=()):
        cur = self.conn.execute(sql, params)
        self.conn.commit()
        return cur

    def query(self, sql, params=()):
        return self.conn.execute(sql, params).fetchall()

    def query_one(self, sql, params=()):
        return self.conn.execute(sql, params).fetchone()

    def close(self):
        self.conn.close()