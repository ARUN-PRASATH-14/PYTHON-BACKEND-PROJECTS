from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from app.models.problem import ProblemCreate, ProblemUpdate, ProblemResponse
from app.services.problem_service import ProblemService
from app.utils.helpers import get_current_user

router = APIRouter(prefix="/api/problems", tags=["Coding Problems"])


@router.get("", response_model=List[ProblemResponse])
def get_problems(
    difficulty: Optional[str] = Query(None, description="Filter by Easy, Medium, or Hard"),
    platform: Optional[str] = Query(None, description="Filter by platform (e.g. LeetCode)"),
    topic: Optional[str] = Query(None, description="Filter by topic"),
    search: Optional[str] = Query(None, description="Search term in title/topic/notes"),
    current_user: dict = Depends(get_current_user)
):
    """Retrieves list of solved coding problems for current user."""
    return ProblemService.get_user_problems(
        user_id=current_user["id"],
        difficulty=difficulty,
        platform=platform,
        topic=topic,
        search=search
    )


@router.post("", response_model=ProblemResponse, status_code=status.HTTP_201_CREATED)
def create_problem(
    prob_data: ProblemCreate,
    current_user: dict = Depends(get_current_user)
):
    """Logs a newly solved coding problem."""
    return ProblemService.create_problem(current_user["id"], prob_data)


@router.get("/{prob_id}", response_model=ProblemResponse)
def get_problem(
    prob_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Retrieves a single solved problem by ID."""
    return ProblemService.get_problem_by_id(current_user["id"], prob_id)


@router.put("/{prob_id}", response_model=ProblemResponse)
def update_problem(
    prob_id: str,
    prob_data: ProblemUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Updates a solved coding problem entry."""
    return ProblemService.update_problem(current_user["id"], prob_id, prob_data)


@router.delete("/{prob_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_problem(
    prob_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Deletes a coding problem entry by ID."""
    ProblemService.delete_problem(current_user["id"], prob_id)
    return None
