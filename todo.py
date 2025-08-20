import json
import os

FILE = "tasks.json"

def load_tasks():
    return json.load(open(FILE)) if os.path.exists(FILE) else []

def save_tasks(tasks):
    json.dump(tasks, open(FILE, "w"), indent=2)

tasks = load_tasks()

while True:
    print("\nTo-Do List:")
    for i, task in enumerate(tasks, 1):
        print(f"{i}. {task}")
    print("Options: [a]dd [d]elete [q]uit")

    choice = input("Choose: ").strip().lower()
    if choice == "a":
        tasks.append(input("New task: "))
    elif choice == "d":
        idx = int(input("Task number: ")) - 1
        if 0 <= idx < len(tasks):
            tasks.pop(idx)
    elif choice == "q":
        save_tasks(tasks)
        break
