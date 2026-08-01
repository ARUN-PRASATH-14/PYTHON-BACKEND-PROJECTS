from typing import List
from fastapi import APIRouter, Depends, Query, HTTPException, status
from app.auth.jwt import get_current_user
from app.database.connection import get_database
from app.services.auth_service import AuthService
from app.models.user import UserResponse

router = APIRouter(prefix="/api/users", tags=["Users"])

@router.get("/search", response_model=List[UserResponse])
async def search_users(
    q: str = Query(..., min_length=1, description="Search query for username or email"),
    current_user: dict = Depends(get_current_user)
):
    db = get_database()
    query_str = q.strip().lower()
    
    # Search for regex match in username or email excluding current user
    cursor = db.users.find({
        "username": {"$ne": current_user["username"]},
        "$or": [
            {"username": {"$regex": query_str, "$options": "i"}},
            {"email": {"$regex": query_str, "$options": "i"}}
        ]
    }).limit(20)

    results = []
    async for user in cursor:
        results.append(AuthService._format_user_response(user))
    return results

@router.get("/{username}", response_model=UserResponse)
async def get_user_profile(
    username: str,
    current_user: dict = Depends(get_current_user)
):
    db = get_database()
    user = await db.users.find_one({"username": username.strip().lower()})
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return AuthService._format_user_response(user)
