from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class TaskPriority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=150, example="Revise Binary Search Trees")
    description: Optional[str] = Field("", max_length=500, example="Solve 3 LC Medium BST problems & review balanced BST balance factor.")
    topic: str = Field(..., min_length=2, max_length=100, example="Data Structures")
    category: str = Field(default="Coding Practice", example="Coding Practice")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM)
    due_date: Optional[str] = Field(None, example="2026-08-05")
    study_time_minutes: int = Field(default=45, ge=5, le=600, example=45)


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=2, max_length=150)
    description: Optional[str] = Field(None, max_length=500)
    topic: Optional[str] = Field(None, min_length=2, max_length=100)
    category: Optional[str] = None
    priority: Optional[TaskPriority] = None
    completed: Optional[bool] = None
    due_date: Optional[str] = None
    study_time_minutes: Optional[int] = Field(None, ge=5, le=600)


class TaskResponse(BaseModel):
    id: str
    user_id: str
    title: str
    description: str
    topic: str
    category: str = "Coding Practice"
    priority: str
    completed: bool
    due_date: Optional[str] = None
    study_time_minutes: int = 45
    created_at: str
    updated_at: str


