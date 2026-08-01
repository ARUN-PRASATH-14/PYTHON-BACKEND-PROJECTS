import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MONGODB_URL: str = os.getenv("MONGODB_URL", "mongodb://localhost:27017/nammachat_db")
    DATABASE_NAME: str = os.getenv("DATABASE_NAME", "nammachat_db")
    JWT_SECRET_KEY: str = os.getenv("SECRET_KEY", "your_secret_jwt_key_here")
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 43200
    UPLOAD_DIR: str = "uploads"
    ALLOWED_FILE_EXTENSIONS: str = "jpg,jpeg,png,gif,webp,svg,pdf,docx,txt,csv,zip,py,java,cpp,c,h,js,ts,html,css,json"
    MAX_FILE_SIZE_MB: int = 15

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()