"""Import every model so Base.metadata is fully populated for Alembic autogenerate
and for create_all() in tests."""

from app.models.base import Base
from app.models.user import User
from app.models.billing import Plan, Subscription, CreditTransaction
from app.models.job import Job, JobStep
from app.models.media import VideoAsset, Transcript, Translation, AudioAsset

__all__ = [
    "Base",
    "User",
    "Plan",
    "Subscription",
    "CreditTransaction",
    "Job",
    "JobStep",
    "VideoAsset",
    "Transcript",
    "Translation",
    "AudioAsset",
]
