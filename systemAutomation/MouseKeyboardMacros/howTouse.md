# Mouse & Keyboard Macros — How to Use

Record your mouse clicks and keyboard input, save them to JSON, then replay them
automatically (a mini AutoHotkey / RPA tool).

## Requirements

- Python 3.8+
- A graphical desktop session (recording needs real mouse/keyboard access)
- **Linux note:** `pynput` needs the `evdev` backend

```bash
sudo apt install python3-dev     # Linux only — provides headers for evdev
```

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Libraries: `pyautogui`, `pynput`

## 2. Run the App

```bash
python main.py
```

You will see the **Mouse Keyboard Macro** window with these buttons:

```
Ready

[Start Recording]
[Stop Recording]
[Save Macro]
[Load Macro]
[Run Macro]
```

## 3. How to Use

### Record a macro

1. Click **Start Recording** (status → "Recording...")
2. Move the mouse and click the buttons/fields you want automated
3. Type the keyboard characters you want replayed
4. Click **Stop Recording** (status → "Recorded N actions")

### Save a macro

1. Click **Save Macro**
2. Choose a filename (e.g. `login_macro.json`) and Save

### Replay a macro

1. Click **Load Macro** and select the saved `.json`
2. Position your mouse ready, then click **Run Macro**
3. The computer repeats your clicks and typing automatically

> ⚠️ Don't touch the mouse while it replays — it will fight your cursor.

## 4. File Format

Macros are plain JSON:

```json
[
  { "type": "click",    "x": 500, "y": 300, "time": 0.0 },
  { "type": "keyboard", "key": "h",          "time": 0.5 }
]
```

A sample lives in `macros/example.json`.

## 5. Troubleshooting

| Problem                                    | Fix                                                   |
| ------------------------------------------ | ----------------------------------------------------- |
| `No module named 'evdev'` (Linux)          | `sudo apt install python3-dev` then `pip install pynput` |
| `pynput` install fails to build            | Same fix as above (needs `gcc` + Python headers)      |
| Recording captures nothing                 | Run from your desktop session, not SSH                |
| Multi-letter keys not typed on replay      | Expected — the player types single characters per event |
