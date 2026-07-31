import uuid
from datetime import datetime, timezone
from fastapi import HTTPException, status
from app.database.database import get_users_table, UserQuery
from app.models.user import UserRegister, UserLogin
from app.utils.helpers import hash_password, verify_password, create_access_token


class AuthService:
    @staticmethod
    def register_user(user_data: UserRegister) -> dict:
        """Registers a new user after verifying unique username & email."""
        users_table = get_users_table()

        # Check existing username
        if users_table.search(UserQuery.username == user_data.username.lower()):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username is already taken."
            )

        # Check existing email
        if users_table.search(UserQuery.email == user_data.email.lower()):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email address is already registered."
            )

        user_id = str(uuid.uuid4())
        hashed_pwd = hash_password(user_data.password)
        created_at = datetime.now(timezone.utc).isoformat()

        user_doc = {
            "id": user_id,
            "username": user_data.username.lower(),
            "email": user_data.email.lower(),
            "hashed_password": hashed_pwd,
            "full_name": user_data.full_name or user_data.username,
            "created_at": created_at
        }

        users_table.insert(user_doc)

        # Create JWT token
        token = create_access_token(data={"sub": user_doc["username"], "user_id": user_id})

        user_response = {
            "id": user_id,
            "username": user_doc["username"],
            "email": user_doc["email"],
            "full_name": user_doc["full_name"],
            "created_at": created_at
        }

        return {
            "access_token": token,
            "token_type": "bearer",
            "user": user_response
        }

    @staticmethod
    def login_user(login_data: UserLogin) -> dict:
        """Authenticates user credentials and returns JWT token."""
        users_table = get_users_table()
        user_records = users_table.search(UserQuery.username == login_data.username.lower())

        if not user_records:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password.",
                headers={"WWW-Authenticate": "Bearer"}
            )

        user = user_records[0]

        if not verify_password(login_data.password, user["hashed_password"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password.",
                headers={"WWW-Authenticate": "Bearer"}
            )

        token = create_access_token(data={"sub": user["username"], "user_id": user["id"]})

        user_response = {
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "full_name": user.get("full_name", user["username"]),
            "created_at": user.get("created_at", "")
        }

        return {
            "access_token": token,
            "token_type": "bearer",
            "user": user_response
        }

    @staticmethod
    def reset_password(reset_data) -> dict:
        """Resets a user's password given their username."""
        users_table = get_users_table()
        target_username = reset_data.username.lower()
        user_records = users_table.search(UserQuery.username == target_username)

        if not user_records:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User '{reset_data.username}' not found. Please check the username."
            )

        user = user_records[0]
        new_hashed_pwd = hash_password(reset_data.new_password)

        users_table.update(
            {"hashed_password": new_hashed_pwd},
            UserQuery.username == target_username
        )

        return {
            "message": f"Password for '{user['username']}' updated successfully. You can now log in."
        }

