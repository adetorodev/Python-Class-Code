# AudioManagement — Project Overview

Desktop music player projects.

## Projects in this folder

| Project                 | Folder     | Type        | How to use                            |
| ----------------------- | ---------- | ----------- | ------------------------------------- |
| Background Music Player | `basic/`   | pygame+Tk   | → [`basic/howTouse.md`](basic/howTouse.md) |
| Advanced Music Player   | `advance/` | PyQt6 MVC   | → [`advance/howTouse.md`](advance/howTouse.md) |

## Shared notes

- Both use **pygame** for audio:

  ```bash
  pip install pygame
  ```

- Drop your `.mp3` / `.wav` files into the `music/` folder to keep them handy.
- On a headless server (no speakers/display) the apps won't be very useful —
  run them on your desktop.