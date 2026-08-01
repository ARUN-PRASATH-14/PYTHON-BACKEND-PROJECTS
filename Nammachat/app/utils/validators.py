import os
from fastapi import HTTPException, status
from app.database.config import settings

ALLOWED_EXTENSIONS = set(settings.ALLOWED_FILE_EXTENSIONS.split(","))

FORBIDDEN_EXTENSIONS = {
    # Audio & Video
    "mp3", "wav", "aac", "flac", "ogg", "mp4", "mkv", "avi", "mov", "webm", "flv",
    # Executables & Scripts
    "exe", "bat", "cmd", "sh", "msi", "dll", "bin", "app", "com", "ps1", "vbs"
}

def validate_uploaded_file(filename: str, file_size_bytes: int):
    if not filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename cannot be empty"
        )
        
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    
    if ext in FORBIDDEN_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Files of type '.{ext}' (Videos, Audio, Executables) are strictly prohibited for security reasons."
        )

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File extension '.{ext}' is not supported. Supported: Images, PDF, DOCX, TXT, CSV, ZIP, and Source Code."
        )

    max_bytes = settings.MAX_FILE_SIZE_MB * 1024 * 1024
    if file_size_bytes > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File size exceeds maximum allowed limit of {settings.MAX_FILE_SIZE_MB}MB."
        )
        
    return ext
