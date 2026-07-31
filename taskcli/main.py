from storage import load_tasks

from task_manager import (
    add_task,
    view_tasks,
    search_task,
    edit_task,
    complete_task,
    delete_task,
    statistics,
    sort_priority,
    sort_due_date
)

from csv_export import export_csv


def menu():

    print("\n" + "=" * 45)
    print("         TASK CLI PRO")
    print("=" * 45)

    print("1. Add Task")
    print("2. View Tasks")
    print("3. Search Task")
    print("4. Edit Task")
    print("5. Complete Task")
    print("6. Delete Task")
    print("7. Statistics")
    print("8. Sort By Priority")
    print("9. Sort By Due Date")
    print("10. Export Tasks to CSV")
    print("11. Exit")


def main():

    tasks = load_tasks()

    while True:

        menu()

        choice = input("\nChoose Option : ")

        if choice == "1":

            add_task(tasks)

        elif choice == "2":

            view_tasks(tasks)

        elif choice == "3":

            search_task(tasks)

        elif choice == "4":

            edit_task(tasks)

        elif choice == "5":

            complete_task(tasks)

        elif choice == "6":

            delete_task(tasks)

        elif choice == "7":

            statistics(tasks)

        elif choice == "8":

            sort_priority(tasks)

        elif choice == "9":

            sort_due_date(tasks)

        elif choice == "10":

            export_csv(tasks)

        elif choice == "11":

            print("\nThank you for using TaskCLI Pro!")

            break

        else:

            print("\nInvalid Choice. Please Try Again.\n")


if __name__ == "__main__":

    main()