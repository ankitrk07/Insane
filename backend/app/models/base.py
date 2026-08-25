import uuid
from datetime import datetime, timezone

from app.database import Base

__all__ = ["Base", "gen_uuid", "utcnow"]


def gen_uuid() -> uuid.UUID:
    return uuid.uuid4()


def utcnow() -> datetime:
    return datetime.now(timezone.utc)
