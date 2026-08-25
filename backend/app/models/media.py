from sqlalchemy import JSON, Boolean, Column, ForeignKey, Numeric, String, Uuid

from app.models.base import Base, gen_uuid


class VideoAsset(Base):
    """All video file variants produced during a job."""

    __tablename__ = "video_assets"

    id = Column(Uuid, primary_key=True, default=gen_uuid)
    job_id = Column(Uuid, ForeignKey("jobs.id"), nullable=False)
    asset_type = Column(String, nullable=False)  # original|upscaled|lip_synced|preview|final
    storage_key = Column(String, nullable=False)
    resolution = Column(String, nullable=True)
    duration_seconds = Column(Numeric(10, 3), nullable=True)
    has_watermark = Column(Boolean, nullable=False, default=False)


class Transcript(Base):
    """Transcription output (source language)."""

    __tablename__ = "transcripts"

    id = Column(Uuid, primary_key=True, default=gen_uuid)
    job_id = Column(Uuid, ForeignKey("jobs.id"), nullable=False)
    language = Column(String, nullable=True)
    segments = Column(JSON, nullable=False, default=list)  # [{"text","start_ms","end_ms"}, ...]


class Translation(Base):
    """Translation output (target language)."""

    __tablename__ = "translations"

    id = Column(Uuid, primary_key=True, default=gen_uuid)
    job_id = Column(Uuid, ForeignKey("jobs.id"), nullable=False)
    target_language = Column(String, nullable=True)
    segments = Column(JSON, nullable=False, default=list)


class AudioAsset(Base):
    """All audio file variants produced during a job."""

    __tablename__ = "audio_assets"

    id = Column(Uuid, primary_key=True, default=gen_uuid)
    job_id = Column(Uuid, ForeignKey("jobs.id"), nullable=False)
    asset_type = Column(String, nullable=False)  # original_mix|isolated_vocal|isolated_bgm|dubbed_vocal|final_mix
    storage_key = Column(String, nullable=False)
