import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.deps import get_current_user
from app.models import Job, JobStep, User, VideoAsset
from app.schemas.job import AddStepRequest, JobCreate, JobOut
from app.services import credits as credits_service
from app.services import payments, storage
from app.services.job_creation import create_job_row, with_steps
from app.tasks.pipeline import enqueue_from_step, enqueue_job
from app.utils.ratelimit import check_rate_limit

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.post("")
def create_job(
    body: JobCreate,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    check_rate_limit(f"jobs:ip:{request.client.host}", settings.job_create_limit_per_ip, settings.job_create_limit_window_seconds)
    check_rate_limit(f"jobs:user:{user.id}", settings.job_create_limit_per_user, settings.job_create_limit_window_seconds)

    if body.source_type == "upload" and not storage.object_exists(body.source_storage_key):
        raise HTTPException(400, "Uploaded object not found in storage — upload may still be in progress")

    eligibility = credits_service.check_job_eligibility(db, user)
    if not eligibility.allowed:
        raise HTTPException(402, eligibility.reason)

    if eligibility.requires_overage_payment:
        job_spec = {**body.model_dump(), "user_id": str(user.id)}
        order = payments.create_overage_order(eligibility.overage_amount_usd, job_spec=job_spec)
        return JSONResponse(status_code=402, content={
            "payment_required": True,
            "razorpay_order": order,
            "razorpay_key_id": settings.razorpay_key_id,
            "amount_usd": eligibility.overage_amount_usd,
            "detail": (
                "You're out of credits. Complete this one-time payment to run the job — "
                "it's created automatically once payment is confirmed."
            ),
        })

    job = create_job_row(db, user, body, eligibility.is_free_trial, eligibility.charge_credit)
    enqueue_job(job.id)
    return JobOut.model_validate(with_steps(db, job))


def _get_owned_job(db: Session, user: User, job_id: uuid.UUID) -> Job:
    job = db.get(Job, job_id)
    if job is None or job.user_id != user.id:
        raise HTTPException(404, "Job not found")
    return job


@router.get("/{job_id}", response_model=JobOut)
def get_job(job_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    job = _get_owned_job(db, user, job_id)
    return with_steps(db, job)


@router.get("")
def list_jobs(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    jobs = db.query(Job).filter_by(user_id=user.id).order_by(Job.created_at.desc()).all()
    return jobs


@router.post("/{job_id}/add-step", response_model=JobOut)
def add_step(job_id: uuid.UUID, body: AddStepRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Lets the user request an extra processing step after seeing the preview
    (e.g. they didn't select lip-sync initially). Updates options_selected so
    the pipeline's option-gated steps behave correctly on the re-run, then
    resets that step + everything downstream and re-enqueues."""
    job = _get_owned_job(db, user, job_id)
    if job.status not in ("awaiting_approval", "failed"):
        raise HTTPException(400, f"Can't add a step while job is '{job.status}'")

    option_key = {
        "enhancing": "upscale", "transcribing": "transcript", "translating": "translate",
        "dubbing": "dub", "lip_syncing": "lip_sync",
    }[body.step_name]
    options = dict(job.options_selected)
    options[option_key] = True
    job.options_selected = options
    db.commit()

    enqueue_from_step(job.id, body.step_name)
    db.refresh(job)
    return with_steps(db, job)


@router.get("/{job_id}/download")
def download_job(job_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    job = _get_owned_job(db, user, job_id)
    if job.status not in ("awaiting_approval", "completed"):
        raise HTTPException(400, f"Job isn't ready to download yet (status: {job.status})")
    if job.is_free_trial:
        raise HTTPException(402, "Download is locked for free-trial videos — choose a plan at /pricing")

    final_asset = db.query(VideoAsset).filter_by(job_id=job.id, asset_type="final").first()
    if final_asset is None:
        raise HTTPException(409, "Final asset not ready yet")

    if job.status == "awaiting_approval":
        job.status = "completed"
        job.completed_at = datetime.now(timezone.utc)
        db.commit()

    url = storage.presign_get(final_asset.storage_key)
    return {"download_url": url, "expires_in_seconds": settings.download_presign_expiry_seconds}
