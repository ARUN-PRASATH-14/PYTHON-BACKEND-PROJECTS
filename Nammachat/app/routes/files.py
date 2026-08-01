import os
import base64
from typing import Optional
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Query, Header, Response, status
from fastapi.responses import FileResponse
from app.auth.jwt import get_current_user, decode_access_token
from app.services.file_service import FileService

router = APIRouter(prefix="/api/files", tags=["File Attachments"])

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    return await FileService.upload_file(file, current_user["username"])

@router.get("/download/{file_id}")
async def download_file(
    file_id: str,
    token: Optional[str] = Query(None),
    authorization: Optional[str] = Header(None)
):
    auth_token = None
    if authorization and authorization.startswith("Bearer "):
        auth_token = authorization.split(" ")[1]
    elif token:
        auth_token = token

    if not auth_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication token missing")

    payload = decode_access_token(auth_token)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    metadata = await FileService.get_file_metadata(file_id)
    file_url = metadata.get("file_url", "")

    # Handle Base64 Data URLs (Vercel Serverless Compatible)
    if file_url.startswith("data:"):
        try:
            header, b64data = file_url.split(",", 1)
            content_type = header.split(";")[0].replace("data:", "")
            file_bytes = base64.b64decode(b64data)
            
            headers = {
                "Content-Disposition": f'inline; filename="{metadata.get("original_name", "file")}"'
            }
            return Response(content=file_bytes, media_type=content_type, headers=headers)
        except Exception:
            raise HTTPException(status_code=500, detail="Failed to decode file binary")

    file_path = metadata.get("file_path", "")
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File binary not found on server storage")

    return FileResponse(
        path=file_path,
        filename=metadata["original_name"],
        media_type="application/octet-stream"
    )
