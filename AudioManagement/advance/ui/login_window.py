"""Login / Register window."""

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTabWidget, QCheckBox, QMessageBox,
)

from authentication.auth import AuthManager, AuthError


class LoginWindow(QDialog):
    """Combined login + register dialog shown before the dashboard."""

    logged_in = pyqtSignal(object)   # emits the logged-in User

    def __init__(self, auth: AuthManager, parent=None):
        super().__init__(parent)
        self.auth = auth
        self.setWindowTitle("Music Player - Sign In")
        self.setMinimumWidth(400)
        self.setModal(True)

        layout = QVBoxLayout(self)

        title = QLabel("🎵 Advanced Music Player")
        title.setObjectName("title")
        title.setAlignment(4)
        layout.addWidget(title)

        subtitle = QLabel("Sign in to your library")
        subtitle.setObjectName("muted")
        subtitle.setAlignment(4)
        layout.addWidget(subtitle)

        self.tabs = QTabWidget(self)
        layout.addWidget(self.tabs)

        self.tabs.addTab(self._build_login_tab(), "Login")
        self.tabs.addTab(self._build_register_tab(), "Register")

        close_btn = QPushButton("Close")
        close_btn.setObjectName("ghost")
        close_btn.clicked.connect(self.reject)
        layout.addWidget(close_btn)

    # ----- login tab -----

    def _build_login_tab(self):
        page = QWidget()
        form = QVBoxLayout(page)
        form.setContentsMargins(16, 16, 16, 16)

        self.login_user = QLineEdit()
        self.login_user.setPlaceholderText("Username")
        self.login_pass = QLineEdit()
        self.login_pass.setPlaceholderText("Password")
        self.login_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.remember = QCheckBox("Remember me")

        form.addWidget(self.login_user)
        form.addWidget(self.login_pass)
        form.addWidget(self.remember)

        login_btn = QPushButton("Login")
        login_btn.clicked.connect(self._do_login)
        login_btn.setDefault(True)
        form.addWidget(login_btn)
        form.addStretch()
        return page

    def _do_login(self):
        try:
            user = self.auth.login(
                self.login_user.text(),
                self.login_pass.text(),
                remember=self.remember.isChecked(),
            )
        except AuthError as e:
            QMessageBox.warning(self, "Login Failed", str(e))
            return
        self.logged_in.emit(user)
        self.accept()

    # ----- register tab -----

    def _build_register_tab(self):
        page = QWidget()
        form = QVBoxLayout(page)
        form.setContentsMargins(16, 16, 16, 16)

        self.reg_user = QLineEdit()
        self.reg_user.setPlaceholderText("Username (min 3 chars)")
        self.reg_email = QLineEdit()
        self.reg_email.setPlaceholderText("Email")
        self.reg_pass = QLineEdit()
        self.reg_pass.setPlaceholderText("Password (min 6 chars)")
        self.reg_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.reg_confirm = QLineEdit()
        self.reg_confirm.setPlaceholderText("Confirm password")
        self.reg_confirm.setEchoMode(QLineEdit.EchoMode.Password)

        form.addWidget(self.reg_user)
        form.addWidget(self.reg_email)
        form.addWidget(self.reg_pass)
        form.addWidget(self.reg_confirm)

        register_btn = QPushButton("Create Account")
        register_btn.clicked.connect(self._do_register)
        form.addWidget(register_btn)
        form.addStretch()
        return page

    def _do_register(self):
        try:
            user = self.auth.register(
                self.reg_user.text(),
                self.reg_email.text(),
                self.reg_pass.text(),
                self.reg_confirm.text(),
            )
        except AuthError as e:
            QMessageBox.warning(self, "Registration Failed", str(e))
            return
        QMessageBox.information(self, "Welcome", f"Account created.\nWelcome, {user.username}!")
        self.auth.current_user = user
        self.logged_in.emit(user)
        self.accept()