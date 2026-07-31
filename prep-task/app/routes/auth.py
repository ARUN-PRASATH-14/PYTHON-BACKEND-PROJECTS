from fastapi import APIRouter, Depends, status
from app.models.user import UserRegister, UserLogin, UserResetPassword, TokenResponse, UserResponse
from app.services.auth_service import AuthService
from app.utils.helpers import get_current_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserRegister):
    """Registers a new user profile and returns access token."""
    return AuthService.register_user(user_data)


@router.post("/login", response_model=TokenResponse)
def login(login_data: UserLogin):
    """Authenticates user and returns JWT token."""
    return AuthService.login_user(login_data)


@router.post("/reset-password")
def reset_password(reset_data: UserResetPassword):
    """Resets user password given their registered username."""
    return AuthService.reset_password(reset_data)


@router.get("/me", response_model=UserResponse)
def get_me(current_user: dict = Depends(get_current_user)):
    """Returns details of currently authenticated user."""
    return current_user

