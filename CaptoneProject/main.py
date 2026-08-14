"""
BizManager Pro - Full Point of Sale & Business Management System.

Entry point: starts at the login window and opens the dashboard on success.
"""

import os
import sys

from database.database import Database
from database import tables
from gui.login import LoginWindow
from gui.dashboard import Dashboard


def setup_database():
    """Create the schema and seed demo data."""
    db = Database()
    tables.create_tables(db)
    tables.seed_data(db)
    return db


def main():
    db = setup_database()

    login = LoginWindow(db)
    login.mainloop()

    if login.logged_in_user is None:
        db.close()
        return  # user closed the login window

    dashboard = Dashboard(db, login.logged_in_user)
    dashboard.mainloop()

    db.close()


if __name__ == "__main__":
    main()