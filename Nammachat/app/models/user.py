from datetime import datetime, timezone
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator

class UserRegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=30, pattern=r"^[a-zA-Z0-9_]+$")
    email: EmailStr
    password: str = Field(..., min_length=6)
    bio: Optional[str] = "Hey there! I am using Nammachat."

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters long.")
        if v.isspace():
            raise ValueError("Password cannot consist of whitespace only.")
        return v

class UserLoginRequest(BaseModel):
    username_or_email: str
    password: str

class PasswordResetRequest(BaseModel):
    username_or_email: str
    new_password: str = Field(..., min_length=6)

    @field_validator("new_password")
    @classmethod
    def validate_new_password_strength(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("New password must be at least 6 characters long.")
        if v.isspace():
            raise ValueError("New password cannot consist of whitespace only.")
        return v

class UserProfileUpdateRequest(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=30, pattern=r"^[a-zA-Z0-9_]+$")
    bio: Optional[str] = Field(None, max_length=200)
    status: Optional[str] = Field(None, max_length=50)
    profile_pic: Optional[str] = None

class UserResponse(BaseModel):
    id: str
    username: str
    email: EmailStr
    profile_pic: str
    bio: str
    status: str
    created_at: str
    last_seen: str
    is_online: bool

    class Config:
        from_attributes = True

class UserInDB(BaseModel):
    username: str
    email: EmailStr
    hashed_password: str
    profile_pic: str = "/static/images/default-avatar.svg"
    bio: str = "Hey there! I am using Nammachat."
    status: str = "Available"
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    last_seen: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    is_online: bool = False
