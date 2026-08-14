# Quiz GUI — How to Use

A Tkinter version of the quiz with clickable options and a leaderboard.

## Requirements

- Python 3.8+
- Tkinter (bundled with Python)

> Linux: if Tkinter is missing — `sudo apt install python3-tk`

## 1. Run the Quiz

```bash
python QuizGUI.py
```

## 2. How to Play

1. Enter your name
2. Select an answer for each question
3. Click **Next** (or submit) to move on
4. Your final score is shown
5. Scores are stored in the leaderboard file

## 3. Adding Questions

Edit the `questions` list at the top of `QuizGUI.py`.

## 4. Troubleshooting

| Problem                    | Fix                              |
| -------------------------- | -------------------------------- |
| `ModuleNotFoundError: tkinter` | `sudo apt install python3-tk` |
| Leaderboard file missing   | It is created automatically when saving a score |