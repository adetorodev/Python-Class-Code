"""Quiz GUI Module — Tkinter quiz that stores questions and leaderboard in SQLite."""
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

import database


class QuizGUI:
    def __init__(self, root):
        self.questions = database.load_questions()
        self.root = root
        self.root.title("Python Quiz (SQLite)")
        self.root.geometry("520x460")
        self.root.resizable(False, False)

        self.index = 0
        self.score = 0
        self.selected = tk.StringVar()

        self.main_frame = ttk.Frame(root, padding=20)
        self.main_frame.pack(fill="both", expand=True)

        self.welcome_screen()

    def clear(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def welcome_screen(self):
        self.clear()
        ttk.Label(self.main_frame, text="Welcome to the Python Quiz!",
                  font=("Segoe UI", 16, "bold")).pack(pady=20)
        ttk.Label(self.main_frame, text=f"You will be asked {len(self.questions)} questions.",
                  font=("Segoe UI", 10)).pack(pady=5)
        ttk.Button(self.main_frame, text="Start Quiz", command=self.start_quiz).pack(pady=20)

    def start_quiz(self):
        self.index = 0
        self.score = 0
        self.show_question()

    def show_question(self):
        self.clear()
        question = self.questions[self.index]

        ttk.Label(self.main_frame,
                  text=f"Question {self.index + 1} of {len(self.questions)}",
                  font=("Segoe UI", 10, "italic")).pack(anchor="w")
        ttk.Label(self.main_frame, text=question["question"],
                  font=("Segoe UI", 12, "bold"), wraplength=460).pack(pady=10)

        self.selected.set("")
        for option in question["options"]:
            ttk.Radiobutton(self.main_frame, text=option, value=option,
                            variable=self.selected).pack(anchor="w", pady=3)

        ttk.Button(self.main_frame, text="Submit Answer", command=self.check_answer).pack(pady=15)

    def check_answer(self):
        question = self.questions[self.index]
        selected = self.selected.get()
        if not selected:
            messagebox.showwarning("No Answer", "Please select an answer first.")
            return

        correct = selected == question["answer"]
        if correct:
            self.score += 1
            messagebox.showinfo("Result", "Correct!")
        else:
            messagebox.showinfo(
                "Result",
                f"Wrong!\nThe correct answer was: {question['answer']}")

        self.index += 1
        if self.index < len(self.questions):
            self.show_question()
        else:
            self.finish_screen()

    def finish_screen(self):
        self.clear()
        ttk.Label(self.main_frame, text="Quiz Complete!",
                  font=("Segoe UI", 16, "bold")).pack(pady=15)
        ttk.Label(self.main_frame,
                  text=f"Your score: {self.score}/{len(self.questions)}",
                  font=("Segoe UI", 12)).pack(pady=10)

        ttk.Label(self.main_frame, text="Enter your name for the leaderboard:",
                  font=("Segoe UI", 10)).pack(pady=5)
        self.name_entry = ttk.Entry(self.main_frame, width=30)
        self.name_entry.pack(pady=5)

        ttk.Button(self.main_frame, text="Save Score",
                   command=self.save_and_show_leaderboard).pack(pady=15)

    def save_and_show_leaderboard(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("No Name", "Please enter your name.")
            return
        database.save_score(name, self.score)
        self.leaderboard_screen()

    def leaderboard_screen(self):
        self.clear()
        ttk.Label(self.main_frame, text="Top 5 Leaderboard",
                  font=("Segoe UI", 16, "bold")).pack(pady=15)

        for rank, player in enumerate(database.top_scores(), start=1):
            ttk.Label(self.main_frame,
                      text=f"{rank}. {player['name']} - {player['score']} points",
                      font=("Segoe UI", 11)).pack(anchor="w", pady=2)

        ttk.Button(self.main_frame, text="Play Again", command=self.start_quiz).pack(pady=20)


def main():
    database.init_db()
    root = tk.Tk()
    QuizGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
