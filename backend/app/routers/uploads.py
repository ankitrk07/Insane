import uuid

from fastapi import APIRouter, Depends, HTTPException

from app.config import settings
from app.deps import get_current_user
from app.schemas.upload import PresignRequest, PresignResponse
from app.services import storage

router = APIRouter(prefix="/api/uploads", tags=["uploads"])

VALID_VIDEO_TYPES = {"video/mp4", "video/quicktime", "video/x-matroska", "video/webm"}


@router.post("/presign", response_model=PresignResponse)
def presign_upload(body: PresignRequest, user=Depends(get_current_user)):
    """Step 1-3 of the direct-to-R2 upload flow: validate, generate a presigned
    PUT URL + storage_key. Does NOT create a job row — that happens once the
    browser finishes uploading (POST /api/jobs)."""
    if body.content_type not in VALID_VIDEO_TYPES:
        raise HTTPException(400, f"Unsupported content type: {body.content_type}")

    max_size = settings.paid_max_upload_bytes if user.has_used_free_trial else settings.free_trial_max_upload_bytes
    if body.file_size > max_size:
        raise HTTPException(400, f"File exceeds the {max_size // (1024 * 1024)}MB limit for your account")

    storage_key = f"uploads/{user.id}/{uuid.uuid4()}-{body.filename}"
    url = storage.presign_put(storage_key, body.content_type)
    return PresignResponse(
        upload_url=url, storage_key=storage_key, expires_in_seconds=settings.upload_presign_expiry_seconds
    )
