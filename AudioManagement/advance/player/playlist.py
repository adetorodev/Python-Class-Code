"""Playlist and library management backed by SQLite."""

import datetime

from database.models import Song, Playlist


class PlaylistManager:
    """Handles playlists, favorites, recently played and library stats."""

    def __init__(self, db):
        self.db = db

    # ==================== Library ====================

    def add_song(self, user_id, metadata, file_path, cover_path):
        """Insert a song from metadata dict, skipping duplicates by file_path."""
        row = self.db.query_one(
            "SELECT id FROM songs WHERE file_path = ?", (file_path,)
        )
        if row:
            return row["id"]

        cur = self.db.execute(
            """
            INSERT INTO songs
            (user_id, title, artist, album, genre, year, track_number,
             duration, bitrate, sample_rate, file_path, cover_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                metadata.get("title") or "Unknown",
                metadata.get("artist") or "Unknown Artist",
                metadata.get("album") or "",
                metadata.get("genre") or "",
                metadata.get("year") or 0,
                metadata.get("track_number") or 0,
                float(metadata.get("duration") or 0),
                metadata.get("bitrate") or 0,
                metadata.get("sample_rate") or 0,
                file_path,
                cover_path,
            ),
        )
        return cur.lastrowid

    def song_exists(self, file_path):
        return self.db.query_one("SELECT id FROM songs WHERE file_path = ?", (file_path,)) is not None

    def all_songs(self, user_id):
        rows = self.db.query(
            """
            SELECT s.*, (f.id IS NOT NULL) AS is_favorite
            FROM songs s
            LEFT JOIN favorites f ON f.song_id = s.id AND f.user_id = ?
            WHERE s.user_id = ?
            ORDER BY s.added_at DESC, s.id DESC
            """,
            (user_id, user_id),
        )
        return [self._song_from_row(r) for r in rows]

    def search_songs(self, user_id, term):
        term = f"%{term}%"
        rows = self.db.query(
            """
            SELECT s.*, (f.id IS NOT NULL) AS is_favorite
            FROM songs s
            LEFT JOIN favorites f ON f.song_id = s.id AND f.user_id = ?
            WHERE s.user_id = ? AND (
                s.title LIKE ? OR s.artist LIKE ? OR s.album LIKE ?
                OR s.genre LIKE ? OR s.file_path LIKE ?
            )
            ORDER BY s.title
            """,
            (user_id, user_id, term, term, term, term, term),
        )
        return [self._song_from_row(r) for r in rows]

    def increment_play(self, song_id, user_id):
        self.db.execute(
            "UPDATE songs SET play_count = play_count + 1 WHERE id = ?", (song_id,)
        )
        self.db.execute(
            "DELETE FROM recently_played WHERE song_id = ? AND user_id = ?",
            (song_id, user_id),
        )
        self.db.execute(
            "INSERT INTO recently_played (user_id, song_id) VALUES (?, ?)",
            (user_id, song_id),
        )
        # keep only the 50 most recent
        self.db.execute(
            """
            DELETE FROM recently_played WHERE id NOT IN (
                SELECT id FROM recently_played
                WHERE user_id = ? ORDER BY played_at DESC LIMIT 50
            )
            """,
            (user_id,),
        )

    # ==================== Favorites ====================

    def toggle_favorite(self, user_id, song_id):
        row = self.db.query_one(
            "SELECT id FROM favorites WHERE user_id = ? AND song_id = ?",
            (user_id, song_id),
        )
        if row:
            self.db.execute(
                "DELETE FROM favorites WHERE user_id = ? AND song_id = ?",
                (user_id, song_id),
            )
            return False
        self.db.execute(
            "INSERT INTO favorites (user_id, song_id) VALUES (?, ?)",
            (user_id, song_id),
        )
        return True

    def is_favorite(self, user_id, song_id):
        return self.db.query_one(
            "SELECT id FROM favorites WHERE user_id = ? AND song_id = ?",
            (user_id, song_id),
        ) is not None

    def favorites(self, user_id):
        rows = self.db.query(
            """
            SELECT s.*, 1 AS is_favorite FROM songs s
            JOIN favorites f ON f.song_id = s.id
            WHERE f.user_id = ? ORDER BY f.created_at DESC
            """,
            (user_id,),
        )
        return [self._song_from_row(r) for r in rows]

    def recently_played(self, user_id):
        rows = self.db.query(
            """
            SELECT s.*, (f.id IS NOT NULL) AS is_favorite
            FROM songs s
            JOIN recently_played rp ON rp.song_id = s.id
            LEFT JOIN favorites f ON f.song_id = s.id AND f.user_id = ?
            WHERE s.user_id = ?
            ORDER BY rp.played_at DESC LIMIT 50
            """,
            (user_id, user_id),
        )
        return [self._song_from_row(r) for r in rows]

    # ==================== Playlists ====================

    def create_playlist(self, user_id, name):
        name = (name or "").strip()
        if not name:
            raise ValueError("Playlist name cannot be empty.")
        cur = self.db.execute(
            "INSERT INTO playlists (user_id, name) VALUES (?, ?)", (user_id, name)
        )
        return cur.lastrowid

    def rename_playlist(self, playlist_id, name):
        self.db.execute(
            "UPDATE playlists SET name = ? WHERE id = ?", (name.strip(), playlist_id)
        )

    def delete_playlist(self, playlist_id):
        self.db.execute("DELETE FROM playlists WHERE id = ?", (playlist_id,))

    def playlists(self, user_id):
        rows = self.db.query(
            """
            SELECT p.*, COUNT(ps.id) AS song_count
            FROM playlists p
            LEFT JOIN playlist_songs ps ON ps.playlist_id = p.id
            WHERE p.user_id = ?
            GROUP BY p.id ORDER BY p.created_at DESC
            """,
            (user_id,),
        )
        return [Playlist.from_row(r) for r in rows]

    def get_playlist(self, playlist_id):
        row = self.db.query_one("SELECT * FROM playlists WHERE id = ?", (playlist_id,))
        return Playlist.from_row(row)

    def add_song_to_playlist(self, playlist_id, song_id):
        if self.db.query_one(
            "SELECT id FROM playlist_songs WHERE playlist_id = ? AND song_id = ?",
            (playlist_id, song_id),
        ):
            return
        position = self.db.query_one(
            "SELECT COALESCE(MAX(position), -1) + 1 AS p FROM playlist_songs WHERE playlist_id = ?",
            (playlist_id,),
        )["p"]
        self.db.execute(
            "INSERT INTO playlist_songs (playlist_id, song_id, position) VALUES (?, ?, ?)",
            (playlist_id, song_id, position),
        )

    def remove_song_from_playlist(self, playlist_id, song_id):
        self.db.execute(
            "DELETE FROM playlist_songs WHERE playlist_id = ? AND song_id = ?",
            (playlist_id, song_id),
        )

    def move_song_in_playlist(self, playlist_id, song_id, direction):
        songs = self.playlist_songs(playlist_id)
        idx = next(
            (i for i, s in enumerate(songs) if s.id == song_id), None
        )
        if idx is None:
            return
        new_idx = idx + direction
        if new_idx < 0 or new_idx >= len(songs):
            return
        songs[idx], songs[new_idx] = songs[new_idx], songs[idx]
        for i, s in enumerate(songs):
            self.db.execute(
                "UPDATE playlist_songs SET position = ? WHERE playlist_id = ? AND song_id = ?",
                (i, playlist_id, s.id),
            )

    def playlist_songs(self, playlist_id):
        rows = self.db.query(
            """
            SELECT s.*, (f.id IS NOT NULL) AS is_favorite
            FROM playlist_songs ps
            JOIN songs s ON s.id = ps.song_id
            LEFT JOIN favorites f ON f.song_id = s.id
            WHERE ps.playlist_id = ?
            ORDER BY ps.position
            """,
            (playlist_id,),
        )
        return [self._song_from_row(r) for r in rows]

    def set_repeat_mode(self, playlist_id, mode):
        self.db.execute(
            "UPDATE playlists SET repeat_mode = ? WHERE id = ?", (mode, playlist_id)
        )

    # ==================== Statistics ====================

    def stats(self, user_id):
        songs = self.all_songs(user_id)
        total_songs = len(songs)
        total_plays = sum(s.play_count for s in songs)
        total_seconds = sum(s.duration for s in songs)

        from collections import Counter
        artist_counter = Counter(s.artist for s in songs if s.artist)
        genre_counter = Counter(s.genre for s in songs if s.genre)
        most_played = max(songs, key=lambda s: s.play_count) if songs else None

        return {
            "total_songs": total_songs,
            "total_plays": total_plays,
            "listening_hours": round(total_seconds / 3600.0, 1),
            "favorite_artist": artist_counter.most_common(1)[0][0] if artist_counter else "N/A",
            "favorite_genre": genre_counter.most_common(1)[0][0] if genre_counter else "N/A",
            "most_played": most_played,
        }

    @staticmethod
    def _song_from_row(row):
        song = Song.from_row(row)
        if "is_favorite" in row.keys():
            song.is_favorite = bool(row["is_favorite"])
        return song