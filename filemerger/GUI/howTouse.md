# File Merger GUI — How to Use

A beautiful, dark-themed desktop app to merge **multiple** PDF or Word (.docx)
files. Supports drag-and-drop, reordering, and a single-click merge.

## Requirements

- Python 3.9+
- A graphical desktop environment

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Libraries: `PyQt6`, `pypdf`, `python-docx`

> **Note (this machine):** the system `lxml` / `cryptography` / `cffi` are
> broken. Reinstall into your user site:
> ```bash
> pip install --user --force-reinstall lxml cffi cryptography
> ```
> Linux Qt tip: `sudo apt install libxcb-cursor0` if the app won't open.

## 2. Run the App

```bash
python main.py
```

## 3. How to Use

### Add files (three ways)

1. **Drag & drop** files anywhere in the drop zone
2. Click **＋ Add Files** and pick multiple files
3. *(Add one type at a time — PDF and DOCX cannot be mixed in one merge)*

### Organize the list

| Button          | Action                         |
| --------------- | ------------------------------ |
| ⬆ Up / ⬇ Down | Change merge order (order matters) |
| 🗑 Remove       | Remove the selected file       |
| ✖ Clear All     | Remove every file              |

The **Format badge** updates automatically (PDF vs Word).

### Choose where to save

Click **📁 Choose Output…** and pick a filename (the correct extension is
added automatically).

### Merge

Click the big green **⚡ MERGE FILES** button.

A success dialog shows the saved path. All files are merged **in the order
shown in the list**.

## 4. Colors (interface)

| Element        | Colour                            |
| -------------- | --------------------------------- |
| Background     | Indigo → navy gradient            |
| Merge button   | Green gradient                    |
| Add button     | Violet → pink gradient            |
| PDF icon       | Red                                |
| DOCX icon      | Blue                               |
| Selected item  | Violet → pink gradient highlight  |

## 5. Troubleshooting

| Problem                  | Fix                                            |
| ------------------------ | ---------------------------------------------- |
| App won't open (Linux)   | `sudo apt install libxcb-cursor0`              |
| `No module named 'PyQt6'`| `pip install -r requirements.txt`              |
| Merge does nothing       | Add at least two files first                   |
| "Not enough files"       | Add 2+ files of the same type                  |
| Can't mix types          | Intended — pick all PDF **or** all DOCX        |