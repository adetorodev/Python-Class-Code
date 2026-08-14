"""Authentication manager: register, login, logout, current user."""

import datetime

from database.models import User
from authentication.password import hash_password, verify_password


class AuthError(Exception):
    pass


class AuthManager:
    """Handles user accounts backed by the SQLite database."""

    def __init__(self, db):
        self.db = db
        self.current_user = None

    # ----- register -----

    def register(self, username, email, password, confirm_password=None):
        username = (username or "").strip()
        email = (email or "").strip()

        if len(username) < 3:
            raise AuthError("Username must be at least 3 characters.")
        if "@" not in email or "." not in email:
            raise AuthError("Please enter a valid email address.")
        if len(password) < 6:
            raise AuthError("Password must be at least 6 characters.")
        if confirm_password is not None and password != confirm_password:
            raise AuthError("Passwords do not match.")

        exists = self.db.query_one(
            "SELECT id FROM users WHERE username = ?", (username,)
        )
        if exists:
            raise AuthError("Username already taken.")

        password_hash = hash_password(password)
        self.db.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, password_hash),
        )
        user_id = self.db.query_one(
            "SELECT id FROM users WHERE username = ?", (username,)
        )["id"]
        return self._load_user(user_id)

    # ----- login -----

    def login(self, username, password, remember=False):
        username = (username or "").strip()
        row = self.db.query_one(
            "SELECT * FROM users WHERE username = ?", (username,)
        )
        if row is None:
            raise AuthError("Username not found.")
        if not verify_password(password, row["password_hash"]):
            raise AuthError("Incorrect password.")

        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.db.execute(
            "UPDATE users SET last_login = ? WHERE id = ?", (now, row["id"])
        )
        self.current_user = User.from_row(row)
        self.current_user.last_login = now
        return self.current_user

    # ----- helpers -----

    def logout(self):
        self.current_user = None

    def _load_user(self, user_id):
        row = self.db.query_one("SELECT * FROM users WHERE id = ?", (user_id,))
        self.current_user = User.from_row(row)
        return self.current_user

    def update_profile_picture(self, user_id, picture_path):
        self.db.execute(
            "UPDATE users SET profile_picture = ? WHERE id = ?",
            (picture_path, user_id),
        )
        if self.current_user and self.current_user.id == user_id:
            self.current_user.profile_picture = picture_path