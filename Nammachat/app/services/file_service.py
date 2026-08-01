import os
import uuid
import math
import base64
from datetime import datetime, timezone
from fastapi import UploadFile, HTTPException, status
from app.database.config import settings
from app.database.connection import get_database
from app.utils.validators import validate_uploaded_file, ALLOWED_EXTENSIONS

class FileService:
    @staticmethod
    def _format_size(size_bytes: int) -> str:
        if size_bytes == 0:
            return "0 B"
        size_name = ("B", "KB", "MB", "GB")
        i = int(math.floor(math.log(size_bytes, 1024)))
        p = math.pow(1024, i)
        s = round(size_bytes / p, 2)
        return f"{s} {size_name[i]}"

    @staticmethod
    def _categorize_type(ext: str) -> str:
        if ext in {"jpg", "jpeg", "png", "gif", "webp", "svg"}:
            return "image"
        elif ext in {"pdf", "docx", "txt", "csv", "zip"}:
            return "document"
        elif ext in {"py", "java", "cpp", "c", "h", "js", "ts", "html", "css", "json"}:
            return "code"
        return "file"

    @classmethod
    async def upload_file(cls, file: UploadFile, uploader_username: str) -> dict:
        content = await file.read()
        file_size = len(content)
        
        # Security validation
        ext = validate_uploaded_file(file.filename, file_size)
        file_category = cls._categorize_type(ext)
        formatted_size = cls._format_size(file_size)
        unique_id = str(uuid.uuid4())
        stored_name = f"{unique_id}.{ext}"

        # Generate Base64 Data URL so uploads work 100% reliably on Vercel Serverless
        b64_content = base64.b64encode(content).decode("utf-8")
        mime_types = {
            "png": "image/png",
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "gif": "image/gif",
            "webp": "image/webp",
            "svg": "image/svg+xml",
            "pdf": "application/pdf",
            "txt": "text/plain",
            "csv": "text/csv",
            "json": "application/json",
            "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        }
        mime = mime_types.get(ext, "application/octet-stream")
        file_url = f"data:{mime};base64,{b64_content}"
        target_path = f"/tmp/{stored_name}"

        # Attempt optional disk save (for local environments)
        try:
            upload_dir = settings.UPLOAD_DIR
            os.makedirs(upload_dir, exist_ok=True)
            local_target = os.path.join(upload_dir, stored_name)
            with open(local_target, "wb") as f:
                f.write(content)
            target_path = local_target
        except Exception:
            pass

        metadata = {
            "file_id": unique_id,
            "original_name": file.filename,
            "stored_name": stored_name,
            "file_path": target_path,
            "file_url": file_url,
            "file_type": file_category,
            "file_extension": ext,
            "file_size": file_size,
            "file_size_formatted": formatted_size,
            "uploaded_by": uploader_username,
            "uploaded_at": datetime.now(timezone.utc).isoformat()
        }

        db = get_database()
        await db.files.insert_one(metadata)
        metadata.pop("_id", None)
        
        return metadata

    @classmethod
    async def get_file_metadata(cls, file_id: str) -> dict:
        db = get_database()
        doc = await db.files.find_one({"file_id": file_id})
        if not doc:
            raise HTTPException(status_code=404, detail="File metadata not found")
        doc.pop("_id", None)
        return doc
