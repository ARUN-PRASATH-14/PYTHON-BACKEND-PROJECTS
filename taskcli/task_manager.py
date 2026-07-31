from storage import save_tasks
from utils import status_color, priority_color


# -------------------------------
# Add Task
# -------------------------------

def add_task(tasks):

    print("\n----- Add New Task -----\n")

    task = input("Task Name : ")
    category = input("Category (Study/Work/Personal): ")
    priority = input("Priority (High/Medium/Low): ")
    due = input("Due Date (DD-MM-YYYY): ")

    tasks.append({
        "task": task,
        "category": category,
        "priority": priority,
        "due_date": due,
        "completed": False
    })

    save_tasks(tasks)

    print("\nTask Added Successfully.\n")


# -------------------------------
# View Tasks
# -------------------------------

def view_tasks(tasks):

    if len(tasks) == 0:

        print("\nNo Tasks Available.\n")
        return

    print("\n" + "=" * 95)

    print(
        f"{'No':<5}"
        f"{'Task':<30}"
        f"{'Category':<15}"
        f"{'Priority':<18}"
        f"{'Due Date':<15}"
        f"{'Status'}"
    )

    print("=" * 95)

    for i, task in enumerate(tasks):

        print(
            f"{i+1:<5}"
            f"{task['task']:<30}"
            f"{task['category']:<15}"
            f"{priority_color(task['priority']):<25}"
            f"{task['due_date']:<15}"
            f"{status_color(task['completed'])}"
        )

    print()


# -------------------------------
# Search Task
# -------------------------------

def search_task(tasks):

    word = input("\nSearch Task : ").lower()

    found = False

    print()

    for i, task in enumerate(tasks):

        if word in task["task"].lower():

            found = True

            print(f"{i+1}. {task['task']}")

    if not found:

        print("No Matching Task Found.")

    print()


# -------------------------------
# Edit Task
# -------------------------------

def edit_task(tasks):

    view_tasks(tasks)

    if len(tasks) == 0:
        return

    number = int(input("Task Number : "))

    if number < 1 or number > len(tasks):

        print("Invalid Task Number\n")
        return

    print()

    tasks[number-1]["task"] = input("New Task : ")

    tasks[number-1]["category"] = input("Category : ")

    tasks[number-1]["priority"] = input("Priority : ")

    tasks[number-1]["due_date"] = input("Due Date : ")

    save_tasks(tasks)

    print("\nTask Updated Successfully.\n")


# -------------------------------
# Complete Task
# -------------------------------

def complete_task(tasks):

    view_tasks(tasks)

    if len(tasks) == 0:
        return

    number = int(input("Task Number : "))

    if number < 1 or number > len(tasks):

        print("Invalid Task Number\n")
        return

    tasks[number-1]["completed"] = True

    save_tasks(tasks)

    print("\nTask Completed.\n")


# -------------------------------
# Delete Task
# -------------------------------

def delete_task(tasks):

    view_tasks(tasks)

    if len(tasks) == 0:
        return

    number = int(input("Task Number : "))

    if number < 1 or number > len(tasks):

        print("Invalid Task Number\n")
        return

    tasks.pop(number-1)

    save_tasks(tasks)

    print("\nTask Deleted.\n")


# -------------------------------
# Statistics
# -------------------------------

def statistics(tasks):

    total = len(tasks)

    completed = 0

    pending = 0

    high = 0

    medium = 0

    low = 0

    for task in tasks:

        if task["completed"]:
            completed += 1
        else:
            pending += 1

        if task["priority"].lower() == "high":
            high += 1

        elif task["priority"].lower() == "medium":
            medium += 1

        else:
            low += 1

    percentage = 0

    if total > 0:
        percentage = (completed / total) * 100

    print("\n========== TASK STATISTICS ==========\n")

    print(f"Total Tasks      : {total}")

    print(f"Completed Tasks  : {completed}")

    print(f"Pending Tasks    : {pending}")

    print(f"Completion Rate  : {percentage:.1f}%")

    print()

    print("Priority")

    print("----------------")

    print(f"High   : {high}")

    print(f"Medium : {medium}")

    print(f"Low    : {low}")

    print()


# -------------------------------
# Sort Priority
# -------------------------------

def sort_priority(tasks):

    order = {
        "High": 1,
        "Medium": 2,
        "Low": 3
    }

    tasks.sort(
        key=lambda task: order.get(task["priority"], 4)
    )

    print("\nTasks Sorted By Priority.\n")


# -------------------------------
# Sort Due Date
# -------------------------------

def sort_due_date(tasks):

    tasks.sort(
        key=lambda task: task["due_date"]
    )

    print("\nTasks Sorted By Due Date.\n")