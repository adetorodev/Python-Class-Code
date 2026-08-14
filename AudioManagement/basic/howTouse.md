# Background Music Player — How to Use

A simple audio player: load a song, play / pause / resume / stop, and adjust
the volume.

## Requirements

- Python 3.8+
- Tkinter (bundled with Python)
- **pygame**

> Linux: if Tkinter is missing — `sudo apt install python3-tk`

## 1. Install Dependencies

```bash
pip install pygame
```

## 2. Put Music Files In Place

Drop your audio files into the `music/` folder:

```
music/
├── song1.mp3
├── song2.mp3
```

## 3. Run the App

```bash
python main.py
```

## 4. How to Use

1. Click **Load Music** and choose an `.mp3` or `.wav` file
2. The song name appears under the title
3. Click **▶ Play** to start
4. Use the controls:

| Button    | Action                   |
| --------- | ------------------------ |
| ▶ Play    | Play the selected song   |
| ⏸ Pause  | Pause playback           |
| ⏯ Resume | Resume paused playback   |
| ⏹ Stop   | Stop playback            |

5. Use the **Volume** slider (0.0 = silent, 0.5 = medium, 1.0 = max)

## 5. Troubleshooting

| Problem                    | Fix                                                |
| -------------------------- | -------------------------------------------------- |
| `No module named 'pygame'` | `pip install pygame`                               |
| Clicking Play does nothing | Load a song first                                  |
| No sound                   | Check system volume / audio device                 |
| Unsupported file format    | Use `.mp3`, `.wav` or `.ogg`                       |