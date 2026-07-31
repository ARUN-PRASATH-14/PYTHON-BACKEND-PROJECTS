import uuid
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import HTTPException, status
from tinydb import Query
from app.database.database import get_tasks_table, TaskQuery
from app.models.task import TaskCreate, TaskUpdate


class TaskService:
    @staticmethod
    def get_user_tasks(
        user_id: str,
        topic: Optional[str] = None,
        completed: Optional[bool] = None,
        search: Optional[str] = None
    ) -> List[dict]:
        """Retrieves and filters user tasks."""
        tasks_table = get_tasks_table()
        records = tasks_table.search(TaskQuery.user_id == user_id)

        filtered = []
        for task in records:
            if topic and task.get("topic", "").lower() != topic.lower():
                continue
            if completed is not None and task.get("completed") != completed:
                continue
            if search:
                term = search.lower()
                title_match = term in task.get("title", "").lower()
                desc_match = term in task.get("description", "").lower()
                topic_match = term in task.get("topic", "").lower()
                if not (title_match or desc_match or topic_match):
                    continue
            filtered.append(task)

        # Sort tasks: pending first, then by creation date descending
        filtered.sort(key=lambda t: (t.get("completed", False), t.get("created_at", "")), reverse=False)
        return filtered

    @staticmethod
    def create_task(user_id: str, task_data: TaskCreate) -> dict:
        """Creates a new preparation task for the user."""
        tasks_table = get_tasks_table()
        task_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()

        task_doc = {
            "id": task_id,
            "user_id": user_id,
            "title": task_data.title,
            "description": task_data.description or "",
            "topic": task_data.topic,
            "category": task_data.category or "Coding Practice",
            "priority": task_data.priority.value if hasattr(task_data.priority, "value") else task_data.priority,
            "completed": False,
            "due_date": task_data.due_date,
            "study_time_minutes": task_data.study_time_minutes or 45,
            "created_at": now,
            "updated_at": now
        }



        tasks_table.insert(task_doc)
        return task_doc

    @staticmethod
    def get_task_by_id(user_id: str, task_id: str) -> dict:
        """Fetches a specific user task by ID."""
        tasks_table = get_tasks_table()
        records = tasks_table.search((TaskQuery.user_id == user_id) & (TaskQuery.id == task_id))
        if not records:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found.")
        return records[0]

    @staticmethod
    def update_task(user_id: str, task_id: str, task_data: TaskUpdate) -> dict:
        """Updates an existing user task."""
        tasks_table = get_tasks_table()
        existing = TaskService.get_task_by_id(user_id, task_id)

        update_fields = {}
        for field, val in task_data.dict(exclude_unset=True).items():
            if val is not None:
                if hasattr(val, "value"):
                    update_fields[field] = val.value
                else:
                    update_fields[field] = val

        update_fields["updated_at"] = datetime.now(timezone.utc).isoformat()

        tasks_table.update(update_fields, (TaskQuery.user_id == user_id) & (TaskQuery.id == task_id))
        existing.update(update_fields)
        return existing

    @staticmethod
    def toggle_task_completion(user_id: str, task_id: str) -> dict:
        """Toggles completed status of a user task."""
        task = TaskService.get_task_by_id(user_id, task_id)
        new_status = not task.get("completed", False)

        tasks_table = get_tasks_table()
        now = datetime.now(timezone.utc).isoformat()
        tasks_table.update(
            {"completed": new_status, "updated_at": now},
            (TaskQuery.user_id == user_id) & (TaskQuery.id == task_id)
        )
        task["completed"] = new_status
        task["updated_at"] = now
        return task

    @staticmethod
    def delete_task(user_id: str, task_id: str) -> bool:
        """Deletes a task by ID."""
        tasks_table = get_tasks_table()
        TaskService.get_task_by_id(user_id, task_id)  # Validate ownership & existence
        tasks_table.remove((TaskQuery.user_id == user_id) & (TaskQuery.id == task_id))
        return True
