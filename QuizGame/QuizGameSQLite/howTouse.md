# Quiz SQLite — How to Use

A Tkinter quiz where questions and the leaderboard are stored in an
**SQLite database** (`quiz.db`).

## Requirements

- Python 3.8+
- Tkinter (bundled with Python)
- SQLite (built into Python)

> Linux: if Tkinter is missing — `sudo apt install python3-tk`

## 1. Run the Quiz

```bash
python QuizSQLite.py
```

The database is created automatically on first run and seeded with questions.

## 2. How to Play

1. Enter your name
2. Choose an answer for each question
3. Your score is saved to the `leaderboard` table
4. You can view previous scores from the leaderboard

## 3. Managing Questions

Questions live in the `questions` table. You can add more directly with any
SQLite tool, or edit the seed data in `database.py`.

## 4. Files

| File         | Purpose                        |
| ------------ | ------------------------------ |
| `QuizSQLite.py` | GUI + game logic            |
| `database.py`   | Schema, seeding, queries    |
| `quiz.db`       | Database (auto-created)     |

## 5. Troubleshooting

| Problem                    | Fix                                    |
| -------------------------- | -------------------------------------- |
| `ModuleNotFoundError: tkinter` | `sudo apt install python3-tk`      |
| Quiz starts empty           | Delete `quiz.db` and rerun to re-seed  |