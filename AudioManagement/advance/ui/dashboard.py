"""Main player dashboard."""

import os

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPixmap, QAction, QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QListWidget,
    QListWidgetItem, QLabel, QPushButton, QSlider, QSplitter, QComboBox,
    QMenu, QMenuBar, QMessageBox, QLineEdit, QFileDialog, QApplication,
    QWidgetAction,
)

from database.models import Song, EQ_PRESETS, EQ_BANDS
from player.metadata import MetadataReader, SUPPORTED_EXTENSIONS
from player.library import LibraryScanner
from player.playlist import PlaylistManager
from player.equalizer import Equalizer
from player.visualizer import Visualizer
from ui.styles import THEMES
from ui.widgets import NameDialog, StatsDialog, MiniPlayer, _load_pixmap


SUPPORTED = SUPPORTED_EXTENSIONS


def fmt_time(seconds):
    seconds = int(seconds)
    return f"{seconds // 60}:{seconds % 60:02d}"


class Dashboard(QMainWindow):
    """Main window shown after a successful login."""

    def __init__(self, db, auth, app, parent=None):
        super().__init__(parent)
        self.db = db
        self.auth = auth
        self.app = app
        self.user = auth.current_user

        self.manager = PlaylistManager(db)
        self.metadata = MetadataReader()
        self.scanner = LibraryScanner(self.metadata)
        self.equalizer = Equalizer()

        from player.player import Player
        self.player = Player(self)

        self.view_mode = "library"
        self.current_playlist_id = None
        self.mini = None
        self.seeking = False

        self.setWindowTitle(f"Advanced Music Player - {self.user.username}")
        self.resize(1000, 680)

        self._build_ui()
        self._build_menu()
        self._connect()
        self._setup_shortcuts()

        self.apply_theme("Dark")
        self.refresh_sidebar()
        self.show_library()

    # ================= UI construction =================

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(8)

        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        root.addWidget(self.splitter, 1)

        # --- Sidebar ---
        self.sidebar = QListWidget()
        self.sidebar.setFixedWidth(190)
        self.splitter.addWidget(self.sidebar)

        # --- Right panel ---
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(8)

        # Search row
        search_row = QHBoxLayout()
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("🔍 Search songs, artists, albums, genres...")
        self.scan_btn = QPushButton("➕ Import Music")
        self.scan_btn.setObjectName("ghost")
        search_row.addWidget(self.search_box, 1)
        search_row.addWidget(self.scan_btn)
        right_layout.addLayout(search_row)

        # Visualizer
        self.visualizer = Visualizer()
        self.visualizer.setFixedHeight(110)
        right_layout.addWidget(self.visualizer)

        # Song list
        self.song_list = QListWidget()
        self.song_list.setAlternatingRowColors(False)
        right_layout.addWidget(self.song_list, 1)

        # Now playing bar
        self._build_now_playing(right_layout)
        # Equalizer bar
        self._build_equalizer(right_layout)

        self.splitter.addWidget(right)
        self.splitter.setStretchFactor(0, 0)
        self.splitter.setStretchFactor(1, 1)
        self.splitter.setSizes([190, 810])

    def _build_now_playing(self, parent):
        bar = QWidget()
        bar.setObjectName("card")
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(12, 10, 12, 10)

        self.cover = QLabel()
        self.cover.setFixedSize(64, 64)
        self.cover.setScaledContents(True)
        lay.addWidget(self.cover)

        info = QVBoxLayout()
        self.song_title = QLabel("Nothing playing")
        self.song_title.setObjectName("section")
        self.song_artist = QLabel("")
        self.song_artist.setObjectName("muted")
        info.addWidget(self.song_title)
        info.addWidget(self.song_artist)
        lay.addLayout(info, 1)

        # controls
        self.shuffle_btn = QPushButton("🔀")
        self.prev_btn = QPushButton("⏮")
        self.play_btn = QPushButton("▶")
        self.next_btn = QPushButton("⏭")
        self.stop_btn = QPushButton("⏹")
        self.repeat_btn = QPushButton("🔁")
        for b in (self.shuffle_btn, self.prev_btn, self.play_btn,
                  self.next_btn, self.stop_btn, self.repeat_btn):
            b.setObjectName("ghost")
            b.setFixedWidth(42)
            b.setFixedHeight(36)
            lay.addWidget(b)

        # seek + time
        seek_col = QVBoxLayout()
        row = QHBoxLayout()
        self.time_label = QLabel("0:00")
        self.time_label.setObjectName("muted")
        self.seek = QSlider(Qt.Orientation.Horizontal)
        self.duration_label = QLabel("0:00")
        self.duration_label.setObjectName("muted")
        row.addWidget(self.time_label)
        row.addWidget(self.seek, 1)
        row.addWidget(self.duration_label)
        seek_col.addLayout(row)

        vol_row = QHBoxLayout()
        vol_row.addWidget(QLabel("🔉"))
        self.volume = QSlider(Qt.Orientation.Horizontal)
        self.volume.setRange(0, 100)
        self.volume.setValue(80)
        vol_row.addWidget(self.volume, 1)
        seek_col.addLayout(vol_row)

        lay.addLayout(seek_col, 3)

        self.mini_btn = QPushButton("🪟 Mini")
        self.mini_btn.setObjectName("ghost")
        self.eq_toggle = QPushButton("🎚 EQ")
        self.eq_toggle.setObjectName("ghost")
        lay.addWidget(self.mini_btn)
        lay.addWidget(self.eq_toggle)

        parent.addWidget(bar)

    def _build_equalizer(self, parent):
        self.eq_bar = QWidget()
        self.eq_bar.setObjectName("card")
        eq_lay = QVBoxLayout(self.eq_bar)
        eq_lay.setContentsMargins(12, 8, 12, 8)

        head = QHBoxLayout()
        head.addWidget(QLabel("Equalizer"), 1)
        self.eq_preset = QComboBox()
        self.eq_preset.addItems(list(EQ_PRESETS.keys()))
        self.eq_preset.setCurrentText("Flat")
        head.addWidget(self.eq_preset)
        self.eq_reset = QPushButton("Reset")
        self.eq_reset.setObjectName("ghost")
        head.addWidget(self.eq_reset)
        eq_lay.addLayout(head)

        bands = QHBoxLayout()
        self.eq_sliders = []
        for freq in EQ_BANDS:
            col = QVBoxLayout()
            label = QLabel(str(freq) + " Hz")
            label.setObjectName("muted")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            slider = QSlider(Qt.Orientation.Vertical)
            slider.setRange(-60, 60)
            slider.setValue(0)
            slider.setFixedHeight(90)
            self.eq_sliders.append(slider)
            col.addWidget(label)
            col.addWidget(slider, 0, Qt.AlignmentFlag.AlignHCenter)
            bands.addLayout(col)
        eq_lay.addLayout(bands)

        parent.addWidget(self.eq_bar)
        self.eq_bar.hide()

    def _build_menu(self):
        menu_bar = self.menuBar()

        file_menu = menu_bar.addMenu("&File")
        self._add_action(file_menu, "Open Music...", self.open_music, "Ctrl+O")
        self._add_action(file_menu, "Import Folder...", self.scan_music, "Ctrl+Shift+O")
        file_menu.addSeparator()
        self._add_action(file_menu, "Export Playlist", self.export_playlist)
        file_menu.addSeparator()
        self._add_action(file_menu, "Logout", self.logout, "Ctrl+Shift+L")
        self._add_action(file_menu, "Quit", self.close, "Ctrl+Q")

        view_menu = menu_bar.addMenu("&View")
        theme_menu = view_menu.addMenu("Theme")
        for name in THEMES:
            theme_menu.addAction(name, lambda n=name: self.apply_theme(n))
        view_menu.addSeparator()
        self._add_action(view_menu, "Mini Player", self.toggle_mini, "Ctrl+M")
        self._add_action(view_menu, "Statistics", self.show_stats, "Ctrl+S")

        play_menu = menu_bar.addMenu("&Playback")
        self._add_action(play_menu, "Play / Pause", self.toggle_play, "Space")
        self._add_action(play_menu, "Next", self.player.next_track, "Ctrl+N")
        self._add_action(play_menu, "Previous", self.player.previous_track, "Ctrl+P")
        self._add_action(play_menu, "Stop", self.player.stop, "Ctrl+X")

        help_menu = menu_bar.addMenu("&Help")
        self._add_action(help_menu, "About", self._about)

    def _add_action(self, menu, text, slot, shortcut=None):
        action = QAction(text, self)
        action.triggered.connect(slot)
        if shortcut:
            action.setShortcut(QKeySequence(shortcut))
        menu.addAction(action)
        return action

    def _setup_shortcuts(self):
        QShortcut(QKeySequence("Space"), self, activated=self.toggle_play)
        QShortcut(QKeySequence("Ctrl+O"), self, activated=self.open_music)
        QShortcut(QKeySequence("Ctrl+N"), self, activated=self.player.next_track)
        QShortcut(QKeySequence("Ctrl+P"), self, activated=self.player.previous_track)
        QShortcut(QKeySequence("Ctrl+F"), self, activated=self.focus_search)
        QShortcut(QKeySequence("Ctrl+Q"), self, activated=self.close)

    # ================= connections =================

    def _connect(self):
        self.sidebar.currentItemChanged.connect(self._on_sidebar_change)
        self.song_list.itemDoubleClicked.connect(self._on_song_activate)
        self.song_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.song_list.customContextMenuRequested.connect(self._song_menu)
        self.search_box.textChanged.connect(self.refresh_current_view)
        self.scan_btn.clicked.connect(self.scan_music)

        self.play_btn.clicked.connect(self.toggle_play)
        self.prev_btn.clicked.connect(self.player.previous_track)
        self.next_btn.clicked.connect(self.player.next_track)
        self.stop_btn.clicked.connect(self.player.stop)
        self.shuffle_btn.clicked.connect(self.toggle_shuffle)
        self.repeat_btn.clicked.connect(self.toggle_repeat)

        self.volume.valueChanged.connect(self.player.set_volume)
        self.seek.sliderPressed.connect(lambda: setattr(self, "seeking", True))
        self.seek.sliderReleased.connect(self._on_seek_release)
        self.mini_btn.clicked.connect(self.toggle_mini)
        self.eq_toggle.clicked.connect(self.toggle_eq)

        self.eq_preset.currentTextChanged.connect(self._apply_eq_preset)
        self.eq_reset.clicked.connect(self._reset_eq)
        for slider in self.eq_sliders:
            slider.valueChanged.connect(self._on_eq_slider)

        self.player.positionChanged.connect(self._on_position)
        self.player.trackChanged.connect(self._on_track_changed)
        self.player.stateChanged.connect(self._on_state)

    # ================= data / views =================

    def refresh_sidebar(self):
        self.sidebar.clear()

        def add_item(text, data, icon=""):
            item = QListWidgetItem(f"{icon} {text}")
            item.setData(Qt.ItemDataRole.UserRole, data)
            self.sidebar.addItem(item)
            return item

        add_item("Library", ("view", "library"))
        add_item("Favorites", ("view", "favorites"))
        add_item("Recently Played", ("view", "recent"))

        for pl in self.manager.playlists(self.user.id):
            item = QListWidgetItem(f"🎵 {pl.name}")
            item.setData(Qt.ItemDataRole.UserRole, ("playlist", pl.id))
            self.sidebar.addItem(item)

        self.new_playlist_item = add_item("＋ New Playlist", ("new_playlist", None))

    def show_library(self):
        self.view_mode = "library"
        self.current_playlist_id = None
        self._select_sidebar(("view", "library"))
        self.refresh_current_view()

    def _select_sidebar(self, data):
        for i in range(self.sidebar.count()):
            item = self.sidebar.item(i)
            if item.data(Qt.ItemDataRole.UserRole) == data:
                self.sidebar.setCurrentItem(item)
                return

    def refresh_current_view(self):
        songs = self._songs_for_current_view()
        self.song_list.clear()
        for song in songs:
            item = QListWidgetItem(self._song_text(song))
            item.setData(Qt.ItemDataRole.UserRole, song)
            if song.is_favorite:
                item.setText("♥  " + item.text())
            self.song_list.addItem(item)

    def _songs_for_current_view(self):
        term = self.search_box.text().strip()
        if term:
            return self.manager.search_songs(self.user.id, term)

        if self.view_mode == "favorites":
            return self.manager.favorites(self.user.id)
        if self.view_mode == "recent":
            return self.manager.recently_played(self.user.id)
        if self.view_mode == "playlist" and self.current_playlist_id:
            return self.manager.playlist_songs(self.current_playlist_id)
        return self.manager.all_songs(self.user.id)

    @staticmethod
    def _song_text(song):
        fav = "♥ " if song.is_favorite else "   "
        return f"{fav}{song.title}   —   {song.artist or 'Unknown Artist'}   [{song.duration_text}]"

    # ================= sidebar handling =================

    def _on_sidebar_change(self, current, _previous):
        if current is None:
            return
        data = current.data(Qt.ItemDataRole.UserRole)
        if data is None:
            return
        kind, value = data

        if kind == "view":
            self.view_mode = value
            self.current_playlist_id = None
            self.refresh_current_view()
        elif kind == "playlist":
            self.view_mode = "playlist"
            self.current_playlist_id = value
            self.refresh_current_view()
        elif kind == "new_playlist":
            self._new_playlist()

    # ================= song interactions =================

    def _selected_song(self):
        item = self.song_list.currentItem()
        if item is None:
            return None
        return item.data(Qt.ItemDataRole.UserRole)

    def _on_song_activate(self, item):
        self._play_index(self.song_list.row(item))

    def _play_index(self, index):
        songs = self._songs_for_current_view()
        if not songs:
            return
        self.player.play_queue(songs, index)
        self._on_track_changed(self.player.index)
        self.refresh_current_view()

    def _on_track_changed(self, index):
        song = self.player.current_song()
        if song is None:
            return
        self.manager.increment_play(song.id, self.user.id)
        self.song_title.setText(song.title)
        self.song_artist.setText(song.artist or "Unknown Artist")
        self.duration_label.setText(fmt_time(song.duration))
        self.seek.setRange(0, max(1, int(song.duration * 1000)))

        cover = song.cover_path
        if cover and os.path.exists(cover):
            self.cover.setPixmap(_load_pixmap(cover, 64))
        else:
            default = self.metadata.make_default_cover("covers")
            self.cover.setPixmap(_load_pixmap(default, 64))

        self.visualizer.set_gains(self.equalizer.band_gains)
        if self.mini:
            self.mini.update_song(song, cover)
        self._update_favorite_button()

    def _on_position(self, ms):
        if self.seeking:
            return
        self.seek.setValue(ms)
        self.time_label.setText(fmt_time(ms / 1000.0))

    def _on_seek_release(self):
        self.seeking = False
        self.player.seek(self.seek.value())

    def _on_state(self, state):
        self.play_btn.setText("⏸" if state == "playing" else "▶")
        if self.mini:
            self.mini.set_playing(state == "playing")

    def _song_menu(self, pos):
        song = self._selected_song()
        if song is None:
            return
        menu = QMenu(self)
        menu.addAction("▶ Play", lambda: self._play_index(self.song_list.currentRow()))
        if self.view_mode == "playlist" and self.current_playlist_id:
            menu.addAction("Remove from Playlist", lambda: self._remove_from_playlist(song))
            menu.addAction("▲ Move Up", lambda: self._move_playlist_song(song, -1))
            menu.addAction("▼ Move Down", lambda: self._move_playlist_song(song, 1))
        menu.addAction("♡ Favorite", lambda: self._toggle_favorite(song))
        add_menu = menu.addMenu("Add to Playlist")
        for pl in self.manager.playlists(self.user.id):
            add_menu.addAction(pl.name, lambda p=pl.id: self._add_to_playlist(song, p))
        add_menu.addAction("＋ New Playlist...", lambda: self._new_playlist_and_add(song))
        menu.addAction("🗑 Remove from Library", lambda: self._remove_song(song))
        menu.exec(self.song_list.mapToGlobal(pos))

    # ================= actions =================

    def toggle_play(self):
        if self.player.is_playing():
            self.player.pause()
        elif self.player.current_song():
            self.player.resume()
        else:
            songs = self._songs_for_current_view()
            if songs:
                self.player.play_queue(songs, 0)

    def toggle_shuffle(self):
        self.player.set_shuffle(not self.player.shuffle)
        self.shuffle_btn.setObjectName("" if self.player.shuffle else "ghost")
        self._restyle(self.shuffle_btn)

    def toggle_repeat(self):
        self.player.set_repeat(not self.player.repeat)
        self.repeat_btn.setObjectName("" if self.player.repeat else "ghost")
        self._restyle(self.repeat_btn)

    def _restyle(self, widget):
        style = widget.style()
        style.unpolish(widget)
        style.polish(widget)

    def toggle_eq(self):
        self.eq_bar.setVisible(not self.eq_bar.isVisible())
        self.eq_toggle.setText("🎚 EQ")  # keep simple

    def _apply_eq_preset(self, name):
        self.equalizer.apply_preset(name)
        gains = self.equalizer.band_gains
        for slider, gain in zip(self.eq_sliders, gains):
            slider.blockSignals(True)
            slider.setValue(int(gain * 10))
            slider.blockSignals(False)
        self.visualizer.set_gains(gains)

    def _reset_eq(self):
        self.equalizer.reset()
        self.eq_preset.setCurrentText("Flat")
        for slider in self.eq_sliders:
            slider.blockSignals(True)
            slider.setValue(0)
            slider.blockSignals(False)
        self.visualizer.set_gains([0.0] * 5)

    def _on_eq_slider(self, _value):
        gains = [s.value() / 10.0 for s in self.eq_sliders]
        self.equalizer.band_gains = gains
        self.equalizer.enabled = any(abs(g) > 0.05 for g in gains)
        self.visualizer.set_gains(gains)

    def _toggle_favorite(self, song):
        fav = self.manager.toggle_favorite(self.user.id, song.id)
        song.is_favorite = fav
        if self.view_mode == "favorites" and not fav:
            self.refresh_current_view()
        else:
            self.refresh_current_view()

    def _update_favorite_button(self):
        song = self.player.current_song()
        if song:
            song.is_favorite = self.manager.is_favorite(self.user.id, song.id)

    def _add_to_playlist(self, song, playlist_id):
        self.manager.add_song_to_playlist(playlist_id, song.id)

    def _remove_from_playlist(self, song):
        self.manager.remove_song_from_playlist(self.current_playlist_id, song.id)
        self.refresh_current_view()

    def _move_playlist_song(self, song, direction):
        self.manager.move_song_in_playlist(self.current_playlist_id, song.id, direction)
        self.refresh_current_view()

    def _remove_song(self, song):
        if QMessageBox.question(self, "Remove", f"Remove '{song.title}' from library?") == QMessageBox.StandardButton.Yes:
            self.db.execute("DELETE FROM songs WHERE id = ?", (song.id,))
            self.refresh_current_view()

    def _new_playlist(self):
        dlg = NameDialog("Create Playlist", "Playlist name")
        if dlg.exec() == dlg.DialogCode.Accepted and dlg.get_name():
            self.manager.create_playlist(self.user.id, dlg.get_name())
            self.refresh_sidebar()

    def _new_playlist_and_add(self, song):
        dlg = NameDialog("Create Playlist", "Playlist name")
        if dlg.exec() == dlg.DialogCode.Accepted and dlg.get_name():
            pid = self.manager.create_playlist(self.user.id, dlg.get_name())
            self.manager.add_song_to_playlist(pid, song.id)
            self.refresh_sidebar()

    # ================= import =================

    def open_music(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Open Music", "", "Audio Files (*.mp3 *.wav *.flac *.ogg *.m4a)"
        )
        self._import_files(files)

    def scan_music(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Music Folder")
        if not folder:
            return
        files = self.scanner.scan_folder(folder)
        self._import_files(files)

    def _import_files(self, files):
        added = 0
        for path in files:
            if not self.metadata.is_supported(path):
                continue
            info = self.metadata.read(path)
            song_id = self.manager.add_song(self.user.id, info, path, None)
            if info["cover"]:
                cover_path = self.metadata.save_cover(info["cover"], song_id, "covers")
                if cover_path:
                    self.db.execute("UPDATE songs SET cover_path = ? WHERE id = ?", (cover_path, song_id))
            added += 1
        if added:
            self.refresh_current_view()
        QMessageBox.information(self, "Import", f"Imported {added} song(s).")

    # ================= export =================

    def export_playlist(self):
        if self.view_mode != "playlist" or not self.current_playlist_id:
            QMessageBox.information(self, "Export", "Select a playlist to export first.")
            return
        pl = self.manager.get_playlist(self.current_playlist_id)
        path, _ = QFileDialog.getSaveFileName(self, "Export Playlist", f"{pl.name}.m3u",
                                              "M3U (*.m3u);;Text (*.txt)")
        if not path:
            return
        songs = self.manager.playlist_songs(self.current_playlist_id)
        with open(path, "w") as f:
            f.write("#EXTM3U\n")
            for s in songs:
                f.write(f"#EXTINF:{int(s.duration)},{s.title} - {s.artist}\n{s.file_path}\n")
        QMessageBox.information(self, "Export", f"Exported {len(songs)} songs.")

    # ================= mini player =================

    def toggle_mini(self):
        if self.mini is not None:
            self.mini.close()
            self.mini = None
            return
        self.mini = MiniPlayer(self)
        self.mini.playPaused.connect(self.toggle_play)
        self.mini.nextRequested.connect(self.player.next_track)
        self.mini.prevRequested.connect(self.player.previous_track)
        self.mini.closed.connect(self._close_mini)
        self.mini.show()
        song = self.player.current_song()
        if song:
            self.mini.update_song(song, song.cover_path)
        self.mini.set_playing(self.player.is_playing())

    def _close_mini(self):
        self.mini = None

    # ================= stats / misc =================

    def show_stats(self):
        StatsDialog(self.manager.stats(self.user.id), self).exec()

    def focus_search(self):
        self.search_box.setFocus()
        self.search_box.selectAll()

    def logout(self):
        self.player.stop()
        self.auth.logout()
        self.close()

    def _about(self):
        QMessageBox.about(
            self, "About",
            "Advanced Music Player\n\n"
            "A portfolio-ready desktop music player built with PyQt6, pygame, "
            "SQLite, mutagen and numpy.\n\n"
            "Features: user accounts, playlists, favorites, album art, "
            "equalizer, visualizer, themes and more.",
        )

    def apply_theme(self, name):
        self.current_theme = name
        from ui.styles import apply_theme
        apply_theme(self.app, name)
        self.refresh_current_view()

    def closeEvent(self, event):
        try:
            self.player.stop()
            if self.mini:
                self.mini.close()
        finally:
            event.accept()