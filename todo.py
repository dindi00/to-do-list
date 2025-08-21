import json
import os
from datetime import datetime

FILE = "tasks.json"
DATE_FMT = "%Y-%m-%d"
VALID_PRIORITIES = {"low", "medium", "high"}

# ----------------- Storage -----------------
def load_tasks():
    if not os.path.exists(FILE):
        return []
    try:
        with open(FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            # migrate old format (list of strings) -> list of dicts
            if data and isinstance(data[0], str):
                return [{"title": t, "done": False, "priority": "medium", "due": None, "created": now()} for t in data]
            return data
    except (json.JSONDecodeError, OSError):
        print("! Warning: tasks.json is corrupted or unreadable. Starting fresh.")
        return []

def save_tasks(tasks):
    tmp = FILE + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=2, ensure_ascii=False)
        os.replace(tmp, FILE)
    except OSError as e:
        print(f"! Failed to save tasks: {e}")

# ----------------- Helpers -----------------
def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def valid_date(s):
    if not s:
        return None
    try:
        datetime.strptime(s, DATE_FMT)
        return s
    except ValueError:
        return None

def normalize_priority(p):
    if not p:
        return "medium"
    p = p.lower().strip()
    return p if p in VALID_PRIORITIES else "medium"

def fmt_task(i, t):
    status = "✔" if t["done"] else " "
    due = f" | due: {t['due']}" if t.get("due") else ""
    pr = t.get("priority", "medium")
    return f"{i:>2}. [{status}] {t['title']} (prio: {pr}){due}"

def list_tasks(tasks, show_all=True, only_done=None):
    if not tasks:
        print("No tasks yet. Add one with 'a'.")
        return
    print("\nTo-Do List:")
    for i, t in enumerate(tasks, 1):
        if only_done is None or t["done"] == only_done:
            print(fmt_task(i, t))
    if show_all:
        print(f"\nTotal: {len(tasks)} | Done: {sum(t['done'] for t in tasks)} | Undone: {sum(not t['done'] for t in tasks)}")

def choose_index(tasks, prompt="Task number: "):
    if not tasks:
        print("No tasks.")
        return None
    try:
        idx = int(input(prompt)) - 1
        if 0 <= idx < len(tasks):
            return idx
        print("Invalid number.")
    except ValueError:
        print("Please enter a valid number.")
    return None

# ----------------- Actions -----------------
def action_add(tasks):
    title = input("Title: ").strip()
    if not title:
        print("Title cannot be empty.")
        return
    pr = normalize_priority(input("Priority [low/medium/high] (default medium): "))
    due = input(f"Due date ({DATE_FMT}) optional: ").strip()
    due = valid_date(due)
    if due is None and due != "":
        # user typed something invalid
        print(f"Invalid date. Skipping due date.")
        due = None
    tasks.append({"title": title, "done": False, "priority": pr, "due": due, "created": now()})
    save_tasks(tasks)
    print("Added.")

def action_delete(tasks):
    idx = choose_index(tasks)
    if idx is None: return
    removed = tasks.pop(idx)
    save_tasks(tasks)
    print(f"Deleted: {removed['title']}")

def action_toggle(tasks):
    idx = choose_index(tasks, "Task number to toggle done: ")
    if idx is None: return
    tasks[idx]["done"] = not tasks[idx]["done"]
    save_tasks(tasks)
    print("Toggled.")

def action_edit(tasks):
    idx = choose_index(tasks, "Task number to edit: ")
    if idx is None: return
    t = tasks[idx]
    print("Leave blank to keep current value.")
    new_title = input(f"Title [{t['title']}]: ").strip()
    new_pr = input(f"Priority [{t.get('priority','medium')}]: ").strip()
    new_due = input(f"Due ({DATE_FMT}) [{t.get('due') or ''}]: ").strip()

    if new_title:
        t["title"] = new_title
    if new_pr:
        t["priority"] = normalize_priority(new_pr)
    if new_due:
        d = valid_date(new_due)
        if d:
            t["due"] = d
        else:
            print("Invalid date. Keeping old due date.")
    save_tasks(tasks)
    print("Updated.")

def action_search(tasks):
    q = input("Keyword (in title, optional): ").strip().lower()
    pr = input("Priority filter [low/medium/high or blank]: ").strip().lower()
    done_str = input("Status filter [done/undone or blank]: ").strip().lower()

    pr_filter = pr if pr in VALID_PRIORITIES else None
    if done_str == "done":
        done_filter = True
    elif done_str == "undone":
        done_filter = False
    else:
        done_filter = None

    results = []
    for i, t in enumerate(tasks, 1):
        if q and q not in t["title"].lower():
            continue
        if pr_filter and t.get("priority","medium") != pr_filter:
            continue
        if done_filter is not None and t["done"] != done_filter:
            continue
        results.append((i, t))

    if not results:
        print("No matches.")
        return
    print("\nSearch results:")
    for i, t in results:
        print(fmt_task(i, t))

def action_clear_completed(tasks):
    before = len(tasks)
    tasks[:] = [t for t in tasks if not t["done"]]
    after = len(tasks)
    save_tasks(tasks)
    print(f"Cleared {before - after} completed task(s).")

# ----------------- Main Loop -----------------
def print_menu():
    print("\nOptions:")
    print("[l]ist  [ld] list done  [lu] list undone")
    print("[a]dd   [e]dit         [t]oggle done")
    print("[d]elete[s]earch       [c]lear completed")
    print("[q]uit")

def main():
    tasks = load_tasks()
    while True:
        list_tasks(tasks, show_all=False)
        print_menu()
        choice = input("Choose: ").strip().lower()

        if choice == "l":
            list_tasks(tasks, show_all=True)
        elif choice == "ld":
            list_tasks(tasks, show_all=True, only_done=True)
        elif choice == "lu":
            list_tasks(tasks, show_all=True, only_done=False)
        elif choice == "a":
            action_add(tasks)
        elif choice == "e":
            action_edit(tasks)
        elif choice == "t":
            action_toggle(tasks)
        elif choice == "d":
            action_delete(tasks)
        elif choice == "s":
            action_search(tasks)
        elif choice == "c":
            action_clear_completed(tasks)
        elif choice == "q":
            save_tasks(tasks)
            print("Bye!")
            break
        else:
            print("Unknown option.")

if __name__ == "__main__":
    main()
