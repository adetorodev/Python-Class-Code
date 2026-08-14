# Background Music Player

A simple desktop audio player built with **Python**, **Pygame mixer** and **Tkinter**.

## Features

- ✅ Load music files (MP3 / WAV)
- ✅ Play music
- ✅ Pause music
- ✅ Resume music
- ✅ Stop music
- ✅ Adjust volume (0.0 - 1.0)
- ✅ Display current song
- ✅ Simple graphical interface

## Project Structure

```
basic/
│
├── main.py
├── music/
│   ├── song1.mp3
│   ├── song2.mp3
│   └── README.txt
│
└── README.md
```

## Installation

Install pygame:

```bash
pip install pygame
```

On some systems you may also need Tkinter (usually bundled with Python):

```bash
# Debian / Ubuntu
sudo apt install python3-tk
```

## Run

```bash
python main.py
```

## How It Works

1. Click **Load Music** and choose an audio file.
2. Click **▶ Play** to start playback.
3. Use **⏸ Pause**, **⏯ Resume** and **⏹ Stop** to control playback.
4. Use the **Volume** slider to change volume.

### Core pygame functions

| Action  | Code                             |
| ------- | -------------------------------- |
| Load    | `pygame.mixer.music.load(song)`  |
| Play    | `pygame.mixer.music.play()`      |
| Pause   | `pygame.mixer.music.pause()`     |
| Resume  | `pygame.mixer.music.unpause()`   |
| Stop    | `pygame.mixer.music.stop()`      |
| Volume  | `pygame.mixer.music.set_volume(v)` |

Volume range: `0.0` = silent, `0.5` = medium, `1.0` = maximum.

## Possible Improvements

- Playlist system (next / previous / shuffle / repeat)
- Music progress bar using `pygame.mixer.music.get_pos()`
- SQLite database to store playlists and metadata
- Dark mode UI
- Package into a standalone app with PyInstaller
