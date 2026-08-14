# 🎵 Advanced Music Player

A **portfolio-ready desktop music player** built with an **MVC-style modular architecture** using Python, PyQt6, pygame, SQLite, mutagen and numpy.

## Technologies

| Component      | Technology        |
| -------------- | ----------------- |
| Language       | Python 3.13+      |
| GUI            | PyQt6             |
| Audio Engine   | pygame.mixer      |
| Database       | SQLite            |
| Album Artwork  | mutagen + Pillow  |
| Metadata       | mutagen           |
| Visualization  | numpy + Qt        |
| Equalizer      | numpy (FFT DSP)   |
| Authentication | SQLite + bcrypt   |
| Themes         | QSS               |

## Features

- ✅ User accounts — register / login / logout with bcrypt password hashing
- ✅ SQLite persistence — users, songs, playlists, favorites, recently played
- ✅ Playlist management — create, rename, delete, reorder, add/remove songs, export (M3U)
- ✅ Album covers — automatic embedded artwork extraction with fallback cover
- ✅ Five-band equalizer (60Hz / 250Hz / 1kHz / 4kHz / 16kHz) with presets
- ✅ Real-time spectrum visualizer (FFT) + waveform mode
- ✅ Instant search by song, artist, album, genre, playlist
- ✅ Dark mode UI with 5 themes (Dark, Light, Midnight, Blue, AMOLED)
- ✅ MP3 metadata extraction (title, artist, album, genre, year, track, duration, art)
- ✅ Favorites ❤️ and Recently Played history
- ✅ Play statistics (total songs, most played, listening hours, favorite artist/genre)
- ✅ Mini player (floating, always-on-top)
- ✅ Keyboard shortcuts
- ✅ Queue / play-next, shuffle and repeat
- ✅ Automatic music library scanner (mp3, wav, flac, ogg, m4a)
- ✅ Fade-in / fade-out playback effects

## Project Structure

```
advance/
├── main.py
├── requirements.txt
├── README.md
├── database/
│   ├── database.py
│   └── models.py
├── authentication/
│   ├── auth.py
│   └── password.py
├── player/
│   ├── player.py
│   ├── equalizer.py
│   ├── visualizer.py
│   ├── metadata.py
│   ├── library.py
│   └── playlist.py
├── ui/
│   ├── dashboard.py
│   ├── login_window.py
│   ├── styles.py
│   └── widgets.py
├── assets/
├── music/          <- drop your audio files here
├── covers/         <- extracted album art
└── exports/        <- exported playlists
```

## Installation

```bash
pip install -r requirements.txt
```

On Debian/Ubuntu ensure Tk / Qt system libs are present if needed:

```bash
sudo apt install libxcb-cursor0
```

## Run

```bash
python main.py
```

Create a new account on the **Register** tab, then log in.

## Keyboard Shortcuts

| Keys       | Action          |
| ---------- | --------------- |
| `Space`    | Play / Pause    |
| `Ctrl+O`   | Open music      |
| `Ctrl+Shift+O` | Import folder |
| `Ctrl+N`   | Next song       |
| `Ctrl+P`   | Previous song   |
| `Ctrl+F`   | Search          |
| `Ctrl+M`   | Mini player     |
| `Ctrl+S`   | Statistics      |
| `Ctrl+Q`   | Quit            |

## Notes

- The equalizer uses a real numpy FFT filter-bank (`equalizer.process_audio`); on-device
  band EQ for live MP3 playback is limited by the `pygame` engine, so the equalizer also
  shapes the spectrum visualizer. For true hardware EQ you can pre-process WAV streams
  with `process_audio`.
- `pydub` is intentionally *not* required because Python 3.13 removed the `audioop`
  module and no compatible `pyaudioop` wheel is available. Decoding/visualization is done
  with numpy + stdlib instead.