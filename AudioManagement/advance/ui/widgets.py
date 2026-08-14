"""Reusable dialogs and widgets."""

import os

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap, QIcon
from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QListWidget, QListWidgetItem, QGridLayout, QMessageBox,
)


class NameDialog(QDialog):
    """Small dialog that asks the user to enter a name."""

    def __init__(self, title="Enter name", placeholder="Name", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        layout = QVBoxLayout(self)

        self.input = QLineEdit()
        self.input.setPlaceholderText(placeholder)
        layout.addWidget(self.input)

        buttons = QHBoxLayout()
        ok = QPushButton("OK")
        ok.clicked.connect(self.accept)
        cancel = QPushButton("Cancel")
        cancel.setObjectName("ghost")
        cancel.clicked.connect(self.reject)
        buttons.addWidget(cancel)
        buttons.addWidget(ok)
        layout.addLayout(buttons)

        self.input.returnPressed.connect(self.accept)

    def get_name(self):
        return self.input.text().strip()


class StatsDialog(QDialog):
    """Shows listening statistics for the current user."""

    def __init__(self, stats, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Play Statistics")
        self.setMinimumWidth(380)
        self.setModal(True)

        layout = QVBoxLayout(self)
        title = QLabel("📊 Play Statistics")
        title.setObjectName("title")
        layout.addWidget(title)

        rows = [
            ("Total Songs", stats["total_songs"]),
            ("Total Plays", stats["total_plays"]),
            ("Listening Hours", stats["listening_hours"]),
            ("Favorite Artist", stats["favorite_artist"]),
            ("Favorite Genre", stats["favorite_genre"]),
        ]
        if stats.get("most_played"):
            rows.append(("Most Played", stats["most_played"].display()))

        grid = QGridLayout()
        for i, (key, value) in enumerate(rows):
            k = QLabel(key)
            k.setObjectName("muted")
            v = QLabel(str(value))
            v.setWordWrap(True)
            grid.addWidget(k, i, 0)
            grid.addWidget(v, i, 1)
        layout.addLayout(grid)

        close = QPushButton("Close")
        close.clicked.connect(self.accept)
        layout.addWidget(close)


class MiniPlayer(QWidget):
    """Compact always-on-top floating player."""

    playPaused = pyqtSignal()
    nextRequested = pyqtSignal()
    prevRequested = pyqtSignal()
    closed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent, Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnTopHint)
        self.setFixedWidth(300)
        self.setWindowTitle("Mini Player")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)

        self.cover = QLabel()
        self.cover.setFixedSize(64, 64)
        self.cover.setScaledContents(True)

        self.info = QLabel("Nothing playing")
        self.info.setObjectName("section")

        top = QHBoxLayout()
        top.addWidget(self.cover)
        top.addWidget(self.info, 1)
        layout.addLayout(top)

        row = QHBoxLayout()
        self.prev_btn = self._btn("⏮")
        self.play_btn = self._btn("▶")
        self.next_btn = self._btn("⏭")
        self.close_btn = self._btn("✕")

        self.prev_btn.clicked.connect(self.prevRequested)
        self.play_btn.clicked.connect(self.playPaused)
        self.next_btn.clicked.connect(self.nextRequested)
        self.close_btn.clicked.connect(self.closed)

        row.addWidget(self.prev_btn)
        row.addWidget(self.play_btn)
        row.addWidget(self.next_btn)
        row.addWidget(self.close_btn)
        layout.addLayout(row)

    def _btn(self, text):
        b = QPushButton(text)
        b.setObjectName("ghost")
        b.setFixedWidth(44)
        return b

    def update_song(self, song, cover_path=None):
        if song is None:
            self.info.setText("Nothing playing")
            self.cover.clear()
            return
        self.info.setText(f"{song.title}\n{song.artist or 'Unknown Artist'}")
        pixmap = _load_pixmap(cover_path or song.cover_path)
        self.cover.setPixmap(pixmap)

    def set_playing(self, playing):
        self.play_btn.setText("⏸" if playing else "▶")


def _load_pixmap(path, size=64):
    pm = QPixmap()
    if path and os.path.exists(path):
        pm.load(path)
    if pm.isNull():
        pm = QPixmap(size, size)
        pm.fill(Qt.GlobalColor.darkGray)
    return pm.scaled(
        size, size,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )


def make_icon(path):
    pm = QPixmap()
    if path and os.path.exists(path):
        pm.load(path)
    return QIcon(pm)