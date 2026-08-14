# ToDoList (Terminal) — How to Use

A colorful terminal task manager backed by SQLite: add, list, toggle, edit,
delete and search tasks with priorities.

## Requirements

- Python 3.8+ (no extra packages)

## 1. Run the App

```bash
python main.py
```

Run from the `ToDoList/` folder root (the script adds the parent folder to
`sys.path` so it can import `database.py`).

## 2. Menu Options

```
[1] Add task      [2] List tasks
[3] Toggle done   [4] Edit task
[5] Delete task   [6] Search
[0] Exit
```

- **1 Add task** — title, optional description, priority `1=Low 2=Medium 3=High`
- **2 List tasks** — filter by status (All / Pending / Done), shows stats
- **3 Toggle done** — mark a task done/undone by ID
- **4 Edit task** — update title, description and priority
- **5 Delete task** — remove a task by ID
- **6 Search** — find tasks by keyword

Colors: High = red, Medium = yellow, Low = green.

## 3. Data

- Stored in `todos.db` (created automatically on first run)
- The shared `database.py` module provides: `add_task`, `get_tasks`, `toggle_task`,
  `update_task`, `delete_task`, `get_stats`, `init_db`

## 4. Troubleshooting

| Problem                    | Fix                                              |
| -------------------------- | ------------------------------------------------ |
| `ModuleNotFoundError` on `database` | Run from the `ToDoList/` folder           |
| `todos.db` missing         | Created automatically when the app first runs    |