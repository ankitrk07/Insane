"""Shared job-row creation, used by both the normal POST /api/jobs path and the
webhook-driven path that finishes creating an overage-paid job once Razorpay
confirms `payment.captured` (see routers/billing.py)."""

from sqlalchemy.orm import Session

from app.constants import PIPELINE_STEPS
from app.models import CreditTransaction, Job, JobStep, User, VideoAsset
from app.schemas.job import JobCreate
from app.services import credits as credits_service
from app.services import storage


def create_job_row(db: Session, user: User, body: JobCreate, is_free_trial: bool, charge_credit: bool) -> Job:
    job = Job(
        user_id=user.id,
        is_free_trial=is_free_trial,
        source_type=body.source_type,
        source_url=body.source_url,
        source_storage_key=body.source_storage_key,
        target_language=body.target_language,
        options_selected=body.options_selected.model_dump(),
        status="queued",
    )
    db.add(job)
    db.flush()

    for i, step_name in enumerate(PIPELINE_STEPS, start=1):
        db.add(JobStep(job_id=job.id, step_name=step_name, step_order=i, status="pending"))

    if is_free_trial:
        user.has_used_free_trial = True
    elif charge_credit:
        sub = credits_service.get_active_subscription(db, user.id)
        sub.credits_remaining -= 1
        job.credits_charged = 1
        db.add(CreditTransaction(user_id=user.id, job_id=job.id, amount=-1, reason="job_processed"))

    db.commit()
    db.refresh(job)
    return job


def with_steps(db: Session, job: Job) -> Job:
    job.steps = db.query(JobStep).filter_by(job_id=job.id).order_by(JobStep.step_order.asc()).all()

    # Not a new endpoint — just enriches the existing GET /api/jobs/{id}
    # response with a short-lived presigned URL for the watermarked preview
    # asset, since the frontend's preview player needs somewhere to play from.
    preview = db.query(VideoAsset).filter_by(job_id=job.id, asset_type="preview").first()
    job.preview_url = storage.presign_get(preview.storage_key) if preview else None

    return job
