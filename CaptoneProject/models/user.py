import hashlib


class User:
    """
    Represents system users.
    """

    def __init__(self, username, password, role):
        self.username = username
        self.password = self.hash_password(password)
        self.role = role

    def hash_password(self, password):
        """
        Encrypt password.
        """
        return hashlib.sha256(password.encode()).hexdigest()

    def verify_password(self, password):
        """
        Check a plain password against the stored hash.
        """
        return self.hash_password(password) == self.password