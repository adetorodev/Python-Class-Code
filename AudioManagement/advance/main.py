"""
Advanced Music Player
=====================

A portfolio-ready desktop music player built with:
- PyQt6 GUI
- pygame.mixer audio engine
- SQLite database (users, songs, playlists, favorites, history)
- mutagen + Pillow metadata & album artwork
- numpy audio visualization and equalizer DSP

Run:  python main.py
"""

import sys

from PyQt6.QtWidgets import QApplication

from database.database import Database
from authentication.auth import AuthManager
from ui.login_window import LoginWindow
from ui.dashboard import Dashboard
from ui.styles import apply_theme


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Advanced Music Player")

    db = Database()
    auth = AuthManager(db)
    apply_theme(app, "Dark")

    login = LoginWindow(auth)
    dashboard = Dashboard(db, auth, app)

    def on_login(user):
        dashboard.user = user
        dashboard.setWindowTitle(f"Advanced Music Player - {user.username}")
        dashboard.refresh_sidebar()
        dashboard.show_library()
        dashboard.show()

    login.logged_in.connect(on_login)
    login.show()

    exit_code = app.exec()
    db.close()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()