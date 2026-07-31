import csv


def export_csv(tasks):

    with open("tasks.csv", "w", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            "Task",
            "Category",
            "Priority",
            "Due Date",
            "Status"
        ])

        for task in tasks:

            writer.writerow([

                task["task"],

                task["category"],

                task["priority"],

                task["due_date"],

                "Completed" if task["completed"] else "Pending"

            ])

    print("\nTasks exported to tasks.csv\n")