# ToDoList — Project Overview

A SQLite-backed task manager in two versions.

## Projects in this folder

| Version   | Folder            | Type             | How to use                              |
| --------- | ----------------- | ---------------- | --------------------------------------- |
| Terminal  | `toDoList_terminal/` | Terminal (colorful) | → [`toDoList_terminal/howTouse.md`](toDoList_terminal/howTouse.md) |
| GUI       | `toDolistGUI/`    | PySide6 desktop  | → [`toDolistGUI/howTouse.md`](toDolistGUI/howTouse.md) |

## Shared notes

- Both share the same `database.py` module (SQLite)
- The database file `todos.db` is created automatically at this level
- To add a task you must define your own `add_task` logic in `database.py`
  (the shared module exposes a `add_task()` stub by default)

## GUI dependencies

The GUI version needs PySide6:

```bash
pip install PySide6
```