# Advanced Music Player — How to Use

A portfolio-ready desktop music player with **user accounts, SQLite library,
playlists, favorites, album art, equalizer, visualizer and themes** (PyQt6).

## Requirements

- Python 3.10+
- PyQt6
- A graphical desktop environment

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Libraries: `PyQt6`, `pygame`, `bcrypt`, `mutagen`, `Pillow`, `numpy`

> Linux: if Qt widgets fail to start — `sudo apt install libxcb-cursor0`

## 2. Add Music

Drop your `.mp3` / `.wav` / `.flac` / `.ogg` / `.m4a` files in the `music/`
folder, or use **Import Folder** inside the app.

## 3. Run the App

```bash
python main.py
```

## 4. Get Started

1. **Register** an account (or log in)
2. **Import Music** (top-right) or `File → Open Music / Import Folder` to scan
   your library
3. Double-click a song to play

## 5. How to Use the Features

| Feature             | How                                                        |
| ------------------- | ---------------------------------------------------------- |
| Search              | Type in the search bar (song / artist / album / genre)     |
| Playlists           | Sidebar → **＋ New Playlist**, right-click song → Add to Playlist |
| Favorites ❤        | Right-click a song → **♡ Favorite**                       |
| Recently Played     | Sidebar → **Recently Played**                              |
| Album Art           | Extracted automatically; fallback cover if none            |
| Equalizer           | **🎚 EQ** button → choose a preset or drag the 5 band sliders |
| Visualizer          | Real-time spectrum shown at the top                        |
| Themes              | `View → Theme` (Dark, Light, Midnight, Blue, AMOLED)       |
| Mini Player         | `View → Mini Player` (floating always-on-top)              |
| Statistics          | `View → Statistics` or `Ctrl+S`                            |
| Export Playlist     | Select a playlist → `File → Export Playlist` (M3U)         |
| Queue / Shuffle / Repeat | Buttons next to the transport controls                 |

### Keyboard shortcuts

| Keys              | Action          |
| ----------------- | --------------- |
| `Space`           | Play / Pause    |
| `Ctrl+O`          | Open music      |
| `Ctrl+Shift+O`    | Import folder   |
| `Ctrl+N` / `Ctrl+P` | Next / Previous |
| `Ctrl+F`          | Search          |
| `Ctrl+M`          | Mini player     |
| `Ctrl+S`          | Statistics      |
| `Ctrl+Q`          | Quit            |

## 6. Data

- Everything persists to `database/music.db` (SQLite)
- Extracted covers are stored in `covers/`

## 7. Troubleshooting

| Problem                       | Fix                                                 |
| ----------------------------- | --------------------------------------------------- |
| `No module named 'PyQt6'`     | `pip install -r requirements.txt`                   |
| Qt platform error on Linux    | `sudo apt install libxcb-cursor0`                   |
| No audio                      | Check your output device; volume slider is on       |
| `pydub` not used              | Intended — Python 3.13 removed `audioop`, so EQ/visualizer use numpy |