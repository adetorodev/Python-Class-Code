"""Quiz Questions Module — Stores all quiz questions, options and correct answers."""
questions = [
    { "question": "What programming language are we learning?",
      "options": ["Java", "Python", "C++", "PHP"],
      "answer": "Python" },
    { "question": "Which keyword creates a function in Python?",
      "options": ["function", "def", "func", "create"],
            "answer": "def" },
    { "question": "Which database comes built into Python?",
      "options": ["MongoDB", "MySQL", "SQLite", "Oracle"],
      "answer": "SQLite" },
    { "question": "Which symbol starts a comment in Python?",
      "options": ["//", "#", "/*", "--"],
      "answer": "#" }
]

import json
FILE_NAME = "leaderboard.json"

def load_scores():
    try:
        with open(FILE_NAME, "r") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []
def save_score(name, score):
    scores = load_scores()
    scores.append({"name": name, "score": score})
    with open(FILE_NAME, "w") as file:
        json.dump(scores, file, indent=4)
def show_leaderboard():
    scores = load_scores()
    scores.sort(key=lambda x: x["score"], reverse=True)
    for player in scores[:5]:
        print(f"{player['name']} - {player['score']} points")

# from scoreboard import save_score, show_leaderboard

def display_question(question):
    print("\n" + question["question"])
    for index, option in enumerate(question["options"], start=1):
        print(f"  {index}. {option}")


def start_quiz():
    score = 0
    for question in questions:
        display_question(question)
        while True:
            try:
                choice = int(input("Choose answer: "))
                if 1 <= choice <= len(question["options"]):
                    break
                print(f"Please select a number between 1 and {len(question['options'])}.")
            except ValueError:
                print("Please enter a valid number.")

        selected = question["options"][choice - 1]
        if selected == question["answer"]:
            print("Correct!")
            score += 1
        else:
            print("Wrong!")
    return score


def main():
    print("Welcome to the Python Quiz!")
    score = start_quiz()
    print(f"\nYour score: {score}/{len(questions)}")
    name = input("Enter your name for the leaderboard: ")
    save_score(name, score)
    print("\nTop 5 leaderboard:")
    show_leaderboard()


if __name__ == "__main__":
    main()