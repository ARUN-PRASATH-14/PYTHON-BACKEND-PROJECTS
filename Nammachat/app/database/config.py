import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MONGODB_URL: str = "mongodb+srv://arunpvt2005_db_user:tZoglkTeh9fDn1i8@cluster0.4dxtbsi.mongodb.net/nammachat_db?retryWrites=true&w=majority"
    DATABASE_NAME: str = "nammachat_db"
    JWT_SECRET_KEY: str = "nammachat_super_secret_jwt_key_2026_production_quality"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 43200
    UPLOAD_DIR: str = "uploads"
    ALLOWED_FILE_EXTENSIONS: str = "jpg,jpeg,png,gif,webp,svg,pdf,docx,txt,csv,zip,py,java,cpp,c,h,js,ts,html,css,json"
    MAX_FILE_SIZE_MB: int = 15

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
