"""Data models for the Advanced Music Player."""

from dataclasses import dataclass, field


@dataclass
class User:
    id: int
    username: str
    email: str = ""
    password_hash: str = ""
    created_at: str = ""
    last_login: str = ""
    profile_picture: str = ""

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row["id"],
            username=row["username"],
            email=row["email"],
            password_hash=row["password_hash"],
            created_at=row["created_at"],
            last_login=row["last_login"],
            profile_picture=row["profile_picture"],
        )


@dataclass
class Song:
    id: int = 0
    title: str = ""
    artist: str = ""
    album: str = ""
    genre: str = ""
    year: int = 0
    track_number: int = 0
    duration: float = 0.0
    bitrate: int = 0
    sample_rate: int = 0
    file_path: str = ""
    cover_path: str = ""
    play_count: int = 0
    added_at: str = ""
    is_favorite: bool = False

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row["id"],
            title=row["title"],
            artist=row["artist"],
            album=row["album"],
            genre=row["genre"],
            year=row["year"],
            track_number=row["track_number"],
            duration=row["duration"],
            bitrate=row["bitrate"],
            sample_rate=row["sample_rate"],
            file_path=row["file_path"],
            cover_path=row["cover_path"],
            play_count=row["play_count"],
            added_at=row["added_at"],
        )

    @property
    def duration_text(self):
        seconds = int(self.duration or 0)
        return f"{seconds // 60}:{seconds % 60:02d}"

    def display(self):
        artist = self.artist or "Unknown Artist"
        return f"{self.title}  -  {artist}"


@dataclass
class Playlist:
    id: int = 0
    user_id: int = 0
    name: str = ""
    repeat_mode: str = "off"
    song_count: int = 0

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row["id"],
            user_id=row["user_id"],
            name=row["name"],
            repeat_mode=row["repeat_mode"],
            song_count=row["song_count"] if "song_count" in row.keys() else 0,
        )


@dataclass
class EqualizerPreset:
    name: str
    gains: list  # list of 5 floats for 60Hz, 250Hz, 1kHz, 4kHz, 16kHz


EQ_BANDS = [60, 250, 1000, 4000, 16000]

EQ_PRESETS = {
    "Flat": EqualizerPreset("Flat", [0, 0, 0, 0, 0]),
    "Pop": EqualizerPreset("Pop", [-1.0, 1.0, 2.0, 1.0, -1.0]),
    "Rock": EqualizerPreset("Rock", [2.0, 1.5, -0.5, 1.0, 2.0]),
    "Classical": EqualizerPreset("Classical", [0.0, 0.0, 0.0, 0.0, -2.0]),
    "Jazz": EqualizerPreset("Jazz", [1.5, 1.0, 0.5, 1.5, 1.0]),
    "Bass Boost": EqualizerPreset("Bass Boost", [5.0, 3.5, 0.0, -1.0, -1.5]),
    "Vocal": EqualizerPreset("Vocal", [-1.5, -1.0, 2.5, 2.5, 0.0]),
    "Dance": EqualizerPreset("Dance", [3.0, 2.0, 0.5, 0.0, -1.0]),
}