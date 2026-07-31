from fastapi import APIRouter, Depends
from app.services.analytics_service import AnalyticsService
from app.utils.helpers import get_current_user

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/charts")
def get_analytics_charts(current_user: dict = Depends(get_current_user)):
    """Returns analytics data formatted for Chart.js (Topic distribution, Difficulty, Platforms, Daily timeline)."""
    return AnalyticsService.get_analytics_data(current_user["id"])
