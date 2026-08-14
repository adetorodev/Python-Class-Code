"""
Authentication service: register, login and password hashing.
"""

from models.user import User


class AuthService:
    """
    Handles user authentication and registration.
    """

    def __init__(self, db):
        self.db = db
        self.current_user = None

    def register(self, username, password, role="Staff"):
        """
        Register a new user. Raises ValueError on duplicates / bad input.
        """
        username = (username or "").strip()
        if len(username) < 3:
            raise ValueError("Username must be at least 3 characters.")
        if not password or len(password) < 4:
            raise ValueError("Password must be at least 4 characters.")
        if role not in ("Admin", "Staff"):
            raise ValueError("Invalid role.")

        existing = self.db.fetchone(
            "SELECT id FROM users WHERE username = ?", (username,)
        )
        if existing:
            raise ValueError("Username already exists.")

        user = User(username, password, role)
        self.db.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            (user.username, user.password, user.role),
        )
        return user

    def login(self, username, password):
        """
        Login a user. Raises ValueError on failure.
        """
        row = self.db.fetchone(
            "SELECT id, username, password, role FROM users WHERE username = ?",
            (username.strip(),),
        )
        if row is None:
            raise ValueError("Username not found.")

        # Re-hash the input the same way the stored hash was produced.
        candidate = User(row["username"], password, row["role"])
        if candidate.password != row["password"]:
            raise ValueError("Incorrect password.")

        self.current_user = dict(row)
        return self.current_user

    def all_users(self):
        return self.db.fetch("SELECT id, username, role FROM users ORDER BY username")

    def change_password(self, user_id, new_password):
        if not new_password or len(new_password) < 4:
            raise ValueError("Password must be at least 4 characters.")
        hashed = User("x", new_password, "Staff").password
        self.db.execute(
            "UPDATE users SET password = ? WHERE id = ?", (hashed, user_id)
        )

    def delete_user(self, user_id):
        self.db.execute("DELETE FROM users WHERE id = ?", (user_id,))