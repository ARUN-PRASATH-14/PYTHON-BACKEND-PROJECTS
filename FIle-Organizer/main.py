import os
import shutil

FILE_TYPES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp"],
    "PDFs": [".pdf"],
    "Documents": [".doc", ".docx", ".txt", ".ppt", ".pptx", ".xls", ".xlsx"],
    "Videos": [".mp4", ".mkv", ".avi", ".mov"],
    "Music": [".mp3", ".wav"],
    "Archives": [".zip", ".rar", ".7z"]
}


def scan_folder(folder):

    if not os.path.exists(folder):
        print("Folder not found!")
        return

    stats = {
        "Images": 0,
        "PDFs": 0,
        "Documents": 0,
        "Videos": 0,
        "Music": 0,
        "Archives": 0,
        "Others": 0
    }

    for file in os.listdir(folder):

        path = os.path.join(folder, file)

        if os.path.isfile(path):

            ext = os.path.splitext(file)[1].lower()

            found = False

            for category, extensions in FILE_TYPES.items():

                if ext in extensions:
                    stats[category] += 1
                    found = True
                    break

            if not found:
                stats["Others"] += 1

    print("\nFolder Summary")
    print("-" * 30)

    for key, value in stats.items():
        print(f"{key:<12}: {value}")


def organize_folder(folder):

    if not os.path.exists(folder):
        print("Folder not found!")
        return

    moved = 0

    for file in os.listdir(folder):

        source = os.path.join(folder, file)

        if os.path.isfile(source):

            ext = os.path.splitext(file)[1].lower()

            moved_file = False

            for category, extensions in FILE_TYPES.items():

                if ext in extensions:

                    destination_folder = os.path.join(folder, category)

                    os.makedirs(destination_folder, exist_ok=True)

                    shutil.move(
                        source,
                        os.path.join(destination_folder, file)
                    )

                    moved += 1
                    moved_file = True
                    break

            if not moved_file:

                other_folder = os.path.join(folder, "Others")

                os.makedirs(other_folder, exist_ok=True)

                shutil.move(
                    source,
                    os.path.join(other_folder, file)
                )

                moved += 1

    print(f"\nSuccessfully moved {moved} files.")


def main():

    print("=" * 40)
    print("       FILE ORGANIZER")
    print("=" * 40)

    folder = input("Enter Folder Path: ")

    while True:

        print("\n1. Scan Folder")
        print("2. Organize Folder")
        print("3. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            scan_folder(folder)

        elif choice == "2":
            organize_folder(folder)

        elif choice == "3":
            print("Thank You!")
            break

        else:
            print("Invalid Choice!")


if __name__ == "__main__":
    main()