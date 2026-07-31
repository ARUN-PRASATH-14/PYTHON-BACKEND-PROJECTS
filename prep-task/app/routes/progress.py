from fastapi import APIRouter, Depends
from app.services.progress_service import ProgressService
from app.utils.helpers import get_current_user

router = APIRouter(prefix="/api/progress", tags=["Progress"])


@router.get("/summary")
def get_progress_summary(current_user: dict = Depends(get_current_user)):
    """Returns overview statistics: tasks completed, solved problems, streak, study hours, and recent activity."""
    return ProgressService.get_progress_summary(current_user["id"])
