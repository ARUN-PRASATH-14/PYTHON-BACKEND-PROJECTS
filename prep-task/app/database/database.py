import os
import json
from tinydb import TinyDB, Query

# Ensure database directory exists (support Vercel serverless /tmp)
if os.environ.get("VERCEL") or os.environ.get("AWS_LAMBDA_FUNCTION_NAME"):
    DB_DIR = "/tmp"
else:
    DB_DIR = os.path.dirname(os.path.abspath(__file__))

DB_FILE = os.path.join(DB_DIR, "preptrack_db.json")


# Ensure DB file exists and contains valid JSON to prevent JSONDecodeError
if not os.path.exists(DB_FILE) or os.path.getsize(DB_FILE) == 0:
    with open(DB_FILE, "w", encoding="utf-8") as f:
        f.write("{}")
else:
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            json.load(f)
    except Exception:
        with open(DB_FILE, "w", encoding="utf-8") as f:
            f.write("{}")

# Initialize TinyDB instance
db = TinyDB(DB_FILE, indent=2, ensure_ascii=False)


# Define tables
users_table = db.table("users")
tasks_table = db.table("tasks")
problems_table = db.table("problems")
progress_table = db.table("progress_logs")

# Query builder instance
UserQuery = Query()
TaskQuery = Query()
ProblemQuery = Query()
ProgressQuery = Query()


def get_db():
    """Returns the primary TinyDB instance."""
    return db


def get_users_table():
    """Returns the users table."""
    return users_table


def get_tasks_table():
    """Returns the tasks table."""
    return tasks_table


def get_problems_table():
    """Returns the problems table."""
    return problems_table


def get_progress_table():
    """Returns the progress logs table."""
    return progress_table
