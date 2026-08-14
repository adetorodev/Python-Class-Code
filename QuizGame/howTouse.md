# QuizGame — Project Overview

Python quiz games built in three versions.

## Projects in this folder

| Version       | Folder               | Type                | How to use                              |
| ------------- | -------------------- | ------------------- | --------------------------------------- |
| Terminal Quiz | `quizgame_teminal/`  | Terminal (JSON scores) | → [`quizgame_teminal/howTouse.md`](quizgame_teminal/howTouse.md) |
| GUI Quiz      | `QuizGameGUI/`       | Tkinter GUI         | → [`QuizGameGUI/howTouse.md`](QuizGameGUI/howTouse.md) |
| SQLite Quiz   | `QuizGameSQLite/`    | Tkinter + SQLite    | → [`QuizGameSQLite/howTouse.md`](QuizGameSQLite/howTouse.md) |

## Shared notes

- No third-party packages required — all use the Python standard library
- Questions are stored in a `questions` list (easy to add more)
- The GUI versions share the leaderboard file from `quizgame_teminal/`