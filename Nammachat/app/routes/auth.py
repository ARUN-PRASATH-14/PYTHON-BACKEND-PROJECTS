from datetime import datetime, timezone
from fastapi import APIRouter, Depends, status
from app.models.user import UserRegisterRequest, UserLoginRequest, PasswordResetRequest, UserProfileUpdateRequest, UserResponse
from app.services.auth_service import AuthService
from app.auth.jwt import get_current_user
from app.database.connection import get_database

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(req: UserRegisterRequest):
    return await AuthService.register_user(req)

@router.post("/login")
async def login(req: UserLoginRequest):
    return await AuthService.login_user(req)

@router.post("/reset-password")
async def reset_password(req: PasswordResetRequest):
    return await AuthService.reset_password(req)

@router.post("/logout")
async def logout(current_user: dict = Depends(get_current_user)):
    db = get_database()
    now_str = datetime.now(timezone.utc).isoformat()
    await db.users.update_one(
        {"username": current_user["username"]},
        {"$set": {"is_online": False, "last_seen": now_str}}
    )
    return {"message": "Successfully logged out"}

@router.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return AuthService._format_user_response(current_user)

@router.put("/profile")
async def update_profile(
    req: UserProfileUpdateRequest,
    current_user: dict = Depends(get_current_user)
):
    return await AuthService.update_user_profile(current_user["username"], req)
