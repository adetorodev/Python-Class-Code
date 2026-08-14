"""MP3 / audio metadata extraction using mutagen."""

import os
import io

from mutagen import File
from mutagen.mp3 import MP3
from mutagen.easyid3 import EasyID3
from mutagen.id3 import ID3, APIC

from PIL import Image


SUPPORTED_EXTENSIONS = (".mp3", ".wav", ".flac", ".ogg", ".m4a")


class MetadataReader:
    """Reads tags and embedded artwork from audio files."""

    @staticmethod
    def is_supported(path):
        return os.path.splitext(path)[1].lower() in SUPPORTED_EXTENSIONS

    @staticmethod
    def read(path):
        """
        Return a dict with title, artist, album, genre, year, track_number,
        duration, bitrate, sample_rate and embedded cover bytes.
        """
        info = {
            "title": None,
            "artist": None,
            "album": None,
            "genre": None,
            "year": None,
            "track_number": None,
            "duration": 0.0,
            "bitrate": None,
            "sample_rate": None,
            "cover": None,
        }

        try:
            audio = File(path, easy=True)
        except Exception:
            audio = None

        if audio is not None and audio.tags:
            tags = audio.tags
            info["title"] = MetadataReader._first(tags, "title")
            info["artist"] = MetadataReader._first(tags, "artist")
            info["album"] = MetadataReader._first(tags, "album")
            info["genre"] = MetadataReader._first(tags, "genre")
            info["year"] = MetadataReader._to_int(MetadataReader._first(tags, "date"))
            info["track_number"] = MetadataReader._to_int(
                MetadataReader._first(tags, "tracknumber")
            )

        # Fallback to file name when no title tag exists
        if not info["title"]:
            info["title"] = os.path.splitext(os.path.basename(path))[0]

        # Duration / bitrate / sample rate
        try:
            if str(path).lower().endswith(".mp3"):
                mp3 = MP3(path)
                info["duration"] = mp3.info.length
                info["bitrate"] = int(mp3.info.bitrate)
                info["sample_rate"] = int(mp3.info.sample_rate)
            else:
                audio_file = File(path)
                if audio_file is not None:
                    info["duration"] = getattr(audio_file.info, "length", 0.0)
                    info["bitrate"] = getattr(audio_file.info, "bitrate", None)
                    info["sample_rate"] = getattr(
                        audio_file.info, "sample_rate", None
                    )
        except Exception:
            pass

        # Embedded artwork
        info["cover"] = MetadataReader._extract_cover(path)
        return info

    # ----- helpers -----

    @staticmethod
    def _first(tags, key):
        try:
            values = tags.get(key)
            if values:
                return str(values[0]).strip()
        except Exception:
            pass
        return None

    @staticmethod
    def _to_int(value):
        try:
            return int(str(value).split("/")[0])
        except (ValueError, AttributeError, TypeError):
            return None

    @staticmethod
    def _extract_cover(path):
        """Return cover image bytes or None."""
        try:
            audio = File(path)
            if audio is not None and audio.tags:
                for key in audio.tags:
                    if isinstance(audio.tags[key], APIC):
                        return bytes(audio.tags[key].data)
                if hasattr(audio.tags, "getall"):
                    apics = audio.tags.getall("APIC")
                    if apics:
                        return bytes(apics[0].data)
        except Exception:
            pass
        return None

    @staticmethod
    def save_cover(cover_bytes, song_id, covers_dir):
        """Save embedded cover bytes to disk and return the file path."""
        if not cover_bytes:
            return None
        try:
            image = Image.open(io.BytesIO(cover_bytes))
            image = image.convert("RGB")
            path = os.path.join(covers_dir, f"cover_{song_id}.jpg")
            image.save(path, "JPEG", quality=85)
            return path
        except Exception:
            return None

    @staticmethod
    def make_default_cover(covers_dir):
        """Generate a simple default cover image if missing."""
        path = os.path.join(covers_dir, "default_cover.jpg")
        if os.path.exists(path):
            return path
        try:
            img = Image.new("RGB", (300, 300), (30, 41, 59))
            img.save(path, "JPEG")
            return path
        except Exception:
            return None