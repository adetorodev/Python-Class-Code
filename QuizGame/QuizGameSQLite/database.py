"""SQLite database module — creates the quiz database, seeds questions and stores scores."""
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "quiz.db")


def get_connection():
    return sqlite3.connect(DB_FILE)


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                option_a TEXT NOT NULL,
                option_b TEXT NOT NULL,
                option_c TEXT NOT NULL,
                option_d TEXT NOT NULL,
                answer TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS leaderboard (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                score INTEGER NOT NULL
            )
        """)
        seed_questions(conn)


def seed_questions(conn):
    count = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
    if count > 0:
        return
    questions = [
        ("What programming language are we learning?", "Java", "Python", "C++", "PHP", "Python"),
        ("Which keyword creates a function in Python?", "function", "def", "func", "create", "def"),
        ("Which database comes built into Python?", "MongoDB", "MySQL", "SQLite", "Oracle", "SQLite"),
        ("Which symbol starts a comment in Python?", "//", "#", "/*", "--", "#"),
        ("Which function converts a string to an integer?", "str()", "int()", "float()", "len()", "int()"),
    ]
    conn.executemany(
        "INSERT INTO questions (question, option_a, option_b, option_c, option_d, answer) VALUES (?, ?, ?, ?, ?, ?)",
        questions,
    )


def load_questions():
    with get_connection() as conn:
        rows = conn.execute("SELECT question, option_a, option_b, option_c, option_d, answer FROM questions").fetchall()
    return [
        {"question": row[0], "options": [row[1], row[2], row[3], row[4]], "answer": row[5]}
        for row in rows
    ]


def save_score(name, score):
    with get_connection() as conn:
        conn.execute("INSERT INTO leaderboard (name, score) VALUES (?, ?)", (name, score))


def top_scores(limit=5):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT name, score FROM leaderboard ORDER BY score DESC, name ASC LIMIT ?", (limit,)
        ).fetchall()
    return [{"name": row[0], "score": row[1]} for row in rows]
