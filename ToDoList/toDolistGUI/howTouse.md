# ToDoList (GUI) — How to Use

A beautiful dark-themed task manager built with **PySide6** + SQLite:
add, edit, delete, toggle done, and filter tasks by status and priority.

## Requirements

- Python 3.9+
- **PySide6**

## 1. Install Dependencies

```bash
pip install PySide6
```

> Linux: if Qt fails to start — `sudo apt install libxcb-cursor0`

## 2. Run the App

```bash
python toDolistGUI/main.py
```

Run from the `ToDoList/` folder root (the GUI imports the shared `database.py`).

## 3. How to Use

| Action      | How                                                       |
| ----------- | -------------------------------------------------------- |
| Add task    | Click **＋ Add Task** → fill title, description, priority |
| Edit task   | Select a task → **✎ Edit**                               |
| Delete task | Select a task → **🗑 Delete**                            |
| Toggle done | Check / uncheck the checkbox beside a task               |
| Filter      | Use the status / priority dropdowns (All / Pending / Done, etc.) |
| Stats       | Live counts shown in the header (e.g. total, done, pending) |

- Each task row shows the title, description, created date, and a colored
  priority badge
- Double-clicking a task opens the edit dialog too

## 4. Data

- Stored in `todos.db` (SQLite), shared with the terminal version

## 5. Troubleshooting

| Problem                          | Fix                                           |
| -------------------------------- | --------------------------------------------- |
| `No module named 'PySide6'`      | `pip install PySide6`                         |
| Qt platform error on Linux       | `sudo apt install libxcb-cursor0`             |
| `ModuleNotFoundError` on `database` | Run from the `ToDoList/` folder           |