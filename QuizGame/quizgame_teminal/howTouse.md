# Terminal Quiz — How to Use

A multiple-choice quiz that runs in the terminal and keeps a JSON leaderboard.

## Requirements

- Python 3.8+ (no extra packages)

## 1. Run the Quiz

```bash
python Quiz.py
```

## 2. How to Play

1. Enter your name
2. Answer each multiple-choice question (type the letter/option)
3. Your score is shown at the end
4. Scores are saved to `leaderboard.json`

## 3. Adding Questions

Open `Quiz.py` and add to the `questions` list:

```python
{ "question": "Your question?",
  "options": ["A", "B", "C", "D"],
  "answer": "B" }
```

## 4. Files

| File              | Purpose                   |
| ----------------- | ------------------------- |
| `Quiz.py`         | Questions + game logic    |
| `leaderboard.json`| Saved scores (auto)       |