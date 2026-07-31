from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, example="johndoe")
    email: EmailStr = Field(..., example="john@example.com")
    password: str = Field(..., min_length=6, max_length=100, example="securepassword123")
    full_name: Optional[str] = Field(None, max_length=100, example="John Doe")


class UserLogin(BaseModel):
    username: str = Field(..., example="johndoe")
    password: str = Field(..., example="securepassword123")


class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    full_name: Optional[str] = None
    created_at: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class UserResetPassword(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, example="johndoe")
    new_password: str = Field(..., min_length=6, max_length=100, example="newpassword123")

