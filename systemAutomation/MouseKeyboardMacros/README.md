# 🖱️ Mouse & Keyboard Macros

A desktop automation app that **records** and **replays** mouse clicks and
keyboard input using Python, Tkinter, `pynput` and `pyautogui`.

## Features

- ✅ GUI using Tkinter
- ✅ Record mouse position clicks
- ✅ Record keyboard input
- ✅ Replay recorded actions
- ✅ Save macros to JSON
- ✅ Load previous macros
- ✅ Start / Stop automation

## Project Structure

```
MouseKeyboardMacros/
│
├── main.py              # GUI application
├── macro.py             # Save / load macro logic
├── recorder.py          # Mouse + keyboard recorder (pynput)
├── player.py            # Macro execution engine (pyautogui)
├── macros/
│   └── example.json
│
└── requirements.txt
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

**Linux note:** `pynput` needs the `evdev` backend, which requires the
Python development headers:

```bash
sudo apt install python3-dev
```

(Also ensure a running X11/Wayland session with an active display.)

## Run

```bash
python main.py
```

## How To Use

1. Click **Start Recording**
2. Move the mouse, click buttons, type characters
3. Click **Stop Recording**
4. Click **Save Macro** to store it as `.json`
5. Click **Load Macro** to load a previous one
6. Click **Run Macro** to replay all recorded actions

## Example Saved Macro

```json
[
  {
    "type": "click",
    "x": 500,
    "y": 300,
    "button": "Button.left",
    "time": 0.0
  },
  {
    "type": "keyboard",
    "key": "hello",
    "time": 0.5
  }
]
```

## Possible Improvements

- Hotkeys (`CTRL + SHIFT + R`) to start recording via `keyboard.GlobalHotKeys()`
- Screen recording + OCR (`opencv-python`, `Pillow`, `easyocr`)
- Macro editor to view/edit recorded steps
- Package into a standalone `.exe` with PyInstaller