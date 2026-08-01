from datetime import datetime, timezone
from fastapi import HTTPException, status
from app.database.connection import get_database
from app.auth.password import hash_password, verify_password
from app.auth.jwt import create_access_token
from app.models.user import UserRegisterRequest, UserLoginRequest, PasswordResetRequest, UserProfileUpdateRequest, UserInDB, UserResponse

class AuthService:
    @staticmethod
    def _format_user_response(user_doc: dict) -> UserResponse:
        return UserResponse(
            id=str(user_doc.get("_id", "")),
            username=user_doc["username"],
            email=user_doc["email"],
            profile_pic=user_doc.get("profile_pic", "/static/images/default-avatar.svg"),
            bio=user_doc.get("bio", "Hey there! I am using Nammachat."),
            status=user_doc.get("status", "Available"),
            created_at=user_doc.get("created_at", datetime.now(timezone.utc).isoformat()),
            last_seen=user_doc.get("last_seen", datetime.now(timezone.utc).isoformat()),
            is_online=user_doc.get("is_online", False)
        )

    @classmethod
    async def register_user(cls, req: UserRegisterRequest):
        db = get_database()
        clean_username = req.username.strip().lower()
        clean_email = req.email.strip().lower()

        # Check existing username case-insensitively
        existing_username = await db.users.find_one({
            "username": {"$regex": f"^{clean_username}$", "$options": "i"}
        })
        if existing_username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username is already taken. Please choose a different username."
            )

        # Check existing email case-insensitively
        existing_email = await db.users.find_one({
            "email": {"$regex": f"^{clean_email}$", "$options": "i"}
        })
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email is already registered. Please sign in or use a different email."
            )

        hashed_pwd = hash_password(req.password)
        now_str = datetime.now(timezone.utc).isoformat()

        new_user = UserInDB(
            username=clean_username,
            email=clean_email,
            hashed_password=hashed_pwd,
            bio=req.bio or "Hey there! I am using Nammachat.",
            created_at=now_str,
            last_seen=now_str,
            is_online=True
        )

        result = await db.users.insert_one(new_user.model_dump())
        created_doc = await db.users.find_one({"_id": result.inserted_id})

        token = create_access_token(data={"sub": clean_username})
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": cls._format_user_response(created_doc)
        }

    @classmethod
    async def login_user(cls, req: UserLoginRequest):
        db = get_database()
        identifier = req.username_or_email.strip().lower()

        user = await db.users.find_one({
            "$or": [
                {"username": identifier},
                {"email": identifier}
            ]
        })
        if not user or not verify_password(req.password, user["hashed_password"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username/email or password"
            )

        now_str = datetime.now(timezone.utc).isoformat()
        await db.users.update_one(
            {"_id": user["_id"]},
            {"$set": {"is_online": True, "last_seen": now_str}}
        )
        user["is_online"] = True
        user["last_seen"] = now_str

        token = create_access_token(data={"sub": user["username"]})
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": cls._format_user_response(user)
        }

    @classmethod
    async def update_user_profile(cls, current_username: str, req: UserProfileUpdateRequest):
        db = get_database()
        user = await db.users.find_one({"username": current_username})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        updates = {}
        new_username = None

        if req.username and req.username.strip().lower() != current_username:
            new_username = req.username.strip().lower()
            existing = await db.users.find_one({"username": new_username})
            if existing:
                raise HTTPException(status_code=400, detail="Username is already taken")
            updates["username"] = new_username

        if req.bio is not None:
            updates["bio"] = req.bio.strip()

        if req.status is not None:
            updates["status"] = req.status.strip()

        if req.profile_pic:
            updates["profile_pic"] = req.profile_pic

        if updates:
            await db.users.update_one({"username": current_username}, {"$set": updates})
            
            # If username changed, update existing messages and conversations where user was sender/receiver
            if new_username:
                await db.messages.update_many({"sender": current_username}, {"$set": {"sender": new_username}})
                await db.messages.update_many({"receiver": current_username}, {"$set": {"receiver": new_username}})

        updated_user = await db.users.find_one({"username": new_username or current_username})
        
        # If username changed, issue a fresh token with updated sub
        token = None
        if new_username:
            token = create_access_token(data={"sub": new_username})

        res = {
            "user": cls._format_user_response(updated_user),
            "message": "Profile updated successfully"
        }
        if token:
            res["access_token"] = token
        return res

    @classmethod
    async def reset_password(cls, req: PasswordResetRequest):
        db = get_database()
        identifier = req.username_or_email.strip().lower()

        user = await db.users.find_one({
            "$or": [
                {"username": identifier},
                {"email": identifier}
            ]
        })
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No account found with this username or email"
            )

        new_hashed = hash_password(req.new_password)
        await db.users.update_one(
            {"_id": user["_id"]},
            {"$set": {"hashed_password": new_hashed}}
        )

        return {"message": "Password changed successfully! Please log in with your new password."}
