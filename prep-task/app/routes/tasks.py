from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from app.models.task import TaskCreate, TaskUpdate, TaskResponse
from app.services.task_service import TaskService
from app.utils.helpers import get_current_user

router = APIRouter(prefix="/api/tasks", tags=["Tasks"])


@router.get("", response_model=List[TaskResponse])
def get_tasks(
    topic: Optional[str] = Query(None, description="Filter by task topic"),
    completed: Optional[bool] = Query(None, description="Filter by completion status"),
    search: Optional[str] = Query(None, description="Search query"),
    current_user: dict = Depends(get_current_user)
):
    """Fetches all tasks for the logged in user with optional topic and status filtering."""
    return TaskService.get_user_tasks(current_user["id"], topic=topic, completed=completed, search=search)


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    task_data: TaskCreate,
    current_user: dict = Depends(get_current_user)
):
    """Creates a new preparation task."""
    return TaskService.create_task(current_user["id"], task_data)


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Retrieves a task by ID."""
    return TaskService.get_task_by_id(current_user["id"], task_id)


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: str,
    task_data: TaskUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Updates a task by ID."""
    return TaskService.update_task(current_user["id"], task_id, task_data)


@router.patch("/{task_id}/complete", response_model=TaskResponse)
def toggle_complete(
    task_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Toggles task completion status."""
    return TaskService.toggle_task_completion(current_user["id"], task_id)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Deletes a task by ID."""
    TaskService.delete_task(current_user["id"], task_id)
    return None
