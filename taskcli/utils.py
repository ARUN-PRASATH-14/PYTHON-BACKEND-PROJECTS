from colorama import Fore, Style, init

init(autoreset=True)


def priority_color(priority):

    if priority == "High":
        return Fore.RED + priority

    elif priority == "Medium":
        return Fore.YELLOW + priority

    return Fore.GREEN + priority


def status_color(done):

    if done:
        return Fore.GREEN + "Completed"

    return Fore.RED + "Pending"