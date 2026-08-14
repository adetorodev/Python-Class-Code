#!/usr/bin/env python3
"""ToDoList — terminal version. A colorful task manager backed by SQLite."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import (
    add_task,
    delete_task,
    get_stats,
    get_tasks,
    init_db,
    toggle_task,
    update_task,
)

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
MAGENTA = "\033[35m"
CYAN = "\033[36m"

PRIORITY_COLORS = {"High": RED, "Medium": YELLOW, "Low": GREEN}


def colored(text, color):
    return f"{color}{text}{RESET}"


def banner():
    print(colored("=" * 52, CYAN))
    print(colored(f"{BOLD}   📝  PYTHON TODOLIST (Terminal)", CYAN))
    print(colored("=" * 52, CYAN))


def menu():
    print()
    print(colored(f"{BOLD}[1]{RESET} Add task    {BOLD}[2]{RESET} List tasks", CYAN))
    print(colored(f"{BOLD}[3]{RESET} Toggle done {BOLD}[4]{RESET} Edit task", CYAN))
    print(colored(f"{BOLD}[5]{RESET} Delete task {BOLD}[6]{RESET} Search", CYAN))
    print(colored(f"{BOLD}[0]{RESET} Exit", CYAN))


def ask_priority():
    while True:
        choice = input(f"{colored('Priority', MAGENTA)} [1=Low, 2=Medium, 3=High] (default 2): ").strip()
        if not choice:
            return "Medium"
        if choice == "1":
            return "Low"
        if choice == "2":
            return "Medium"
        if choice == "3":
            return "High"
        print(colored("Invalid choice, try again.", RED))


def cmd_add():
    title = input(colored("Task title: ", CYAN)).strip()
    if not title:
        print(colored("Title cannot be empty.", RED))
        return
    description = input(colored("Description (optional): ", CYAN)).strip()
    priority = ask_priority()
    task_id = add_task(title, description, priority)
    print(colored(f"✅ Added task #{task_id}.", GREEN))


def print_task(task):
    task_id, title, description, priority, status, created, completed = task
    check = "✔" if status else "☐"
    check_color = GREEN if status else YELLOW
    status_text = colored("Done", GREEN) if status else colored("Pending", YELLOW)
    line = (f"{colored(check, check_color)} #{task_id:>3}  "
            f"{colored(title, BOLD)}  [{colored(priority, PRIORITY_COLORS[priority])}]  {status_text}")
    print(line)
    if description:
        print(f"        {colored(description, DIM)}")
    print(f"        {colored(created, DIM)}")


def cmd_list(search=None):
    tasks = get_tasks(search=search)
    stats = get_stats()
    print()
    if not tasks:
        print(colored("No tasks found.", YELLOW))
        return
    print(colored(f"{BOLD}{len(tasks)} task(s) — "
                  f"{stats['done']} done, {stats['pending']} pending", CYAN))
    for task in tasks:
        print_task(task)


def cmd_toggle():
    task = choose_task("toggle")
    if task is None:
        return
    toggle_task(task[0])
    print(colored("✅ Task updated.", GREEN))


def cmd_edit():
    task = choose_task("edit")
    if task is None:
        return
    task_id = task[0]
    print(colored("Leave blank to keep the current value.", DIM))
    title = input(f"Title [{colored(task[1], CYAN)}]: ").strip() or task[1]
    description = input(f"Description [{colored(task[2], CYAN)}]: ").strip() or task[2]
    print("Priority [1=Low, 2=Medium, 3=High] "
          f"(current: {colored(task[3], PRIORITY_COLORS[task[3]])}): ", end="")
    choice = input().strip()
    priority = {"1": "Low", "2": "Medium", "3": "High"}.get(choice, task[3])
    update_task(task_id, title, description, priority)
    print(colored("✅ Task edited.", GREEN))


def cmd_delete():
    task = choose_task("delete")
    if task is None:
        return
    confirm = input(f"Delete #{task[0]} {colored(task[1], BOLD)}? (y/N): ").strip().lower()
    if confirm == "y":
        delete_task(task[0])
        print(colored("🗑  Task deleted.", RED))
    else:
        print(colored("Cancelled.", YELLOW))


def cmd_search():
    term = input(colored("Search term: ", CYAN)).strip()
    cmd_list(search=term)


def choose_task(action):
    tasks = get_tasks()
    if not tasks:
        print(colored("No tasks yet. Add one first.", YELLOW))
        return None
    print()
    for task in tasks:
        print_task(task)
    print()
    try:
        task_id = int(input(colored(f"Enter task # to {action}: ", CYAN)))
    except ValueError:
        print(colored("Please enter a valid number.", RED))
        return None
    for task in tasks:
        if task[0] == task_id:
            return task
    print(colored(f"No task with id {task_id}.", RED))
    return None


def main():
    init_db()
    banner()
    while True:
        menu()
        choice = input(colored("\nSelect an option: ", MAGENTA)).strip()
        if choice == "1":
            cmd_add()
        elif choice == "2":
            cmd_list()
        elif choice == "3":
            cmd_toggle()
        elif choice == "4":
            cmd_edit()
        elif choice == "5":
            cmd_delete()
        elif choice == "6":
            cmd_search()
        elif choice == "0":
            stats = get_stats()
            print(colored(f"\nGoodbye! You have {stats['pending']} task(s) remaining. 👋", CYAN))
            break
        else:
            print(colored("Invalid option, try again.", RED))


if __name__ == "__main__":
    main()
