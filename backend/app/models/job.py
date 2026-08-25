from sqlalchemy import JSON, Boolean, Column, DateTime, ForeignKey, Integer, String, Text, Uuid

from app.models.base import Base, gen_uuid, utcnow


class Job(Base):
    """Every processing job (trial or paid)."""

    __tablename__ = "jobs"

    id = Column(Uuid, primary_key=True, default=gen_uuid)
    user_id = Column(Uuid, ForeignKey("users.id"), nullable=False)
    is_free_trial = Column(Boolean, nullable=False, default=False)
    source_type = Column(String, nullable=False)  # url|upload
    source_url = Column(String, nullable=True)
    source_storage_key = Column(String, nullable=True)
    target_language = Column(String, nullable=True)
    options_selected = Column(JSON, nullable=False, default=dict)
    status = Column(String, nullable=False, default="queued")
    error_message = Column(Text, nullable=True)
    credits_charged = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    completed_at = Column(DateTime(timezone=True), nullable=True)


class JobStep(Base):
    """Granular per-step tracking, drives the frontend progress UI."""

    __tablename__ = "job_steps"

    id = Column(Uuid, primary_key=True, default=gen_uuid)
    job_id = Column(Uuid, ForeignKey("jobs.id"), nullable=False)
    step_name = Column(String, nullable=False)
    step_order = Column(Integer, nullable=False)
    status = Column(String, nullable=False, default="pending")  # pending|in_progress|completed|skipped|failed
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    error_log = Column(Text, nullable=True)
