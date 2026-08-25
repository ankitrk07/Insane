"""The Celery job pipeline from spec Section 7, steps 1-10.

`process_job` is a plain function (not a Celery task itself) that runs every
step in order, skipping anything already `completed`/`skipped`. That single
property gives us both required behaviors for free:
  - resume-from-failure: retrying just re-invokes process_job; finished steps
    no-op instantly and it picks up at the failed one.
  - POST /api/jobs/{id}/add-step: reset that step + everything downstream back
    to `pending` (see `enqueue_from_step`), then re-invoke process_job.

Steps 2a/2b (enhance_video, separate_audio) are the one place the spec calls
for real Celery parallelism, so those two run as a `group` and are joined
before the rest of the chain continues. Running a real (non-solo) worker pool
is required in production for that join to make progress — see README.
"""

import uuid
from datetime import datetime, timezone

from celery import group
from sqlalchemy.orm import Session

from app.celery_app import celery_app
from app.config import settings
from app.constants import PIPELINE_STEPS, STEP_COMPLETED, STEP_FAILED, STEP_IN_PROGRESS, STEP_SKIPPED
from app.database import SessionLocal
from app.models import AudioAsset, Job, JobStep, Transcript, Translation, VideoAsset
from app.services import audio_separation, downloader, dubbing, gpu_orchestration, lipsync, muxer, upscaling
from app.services import transcription as transcription_service
from app.services import translation as translation_service
from app.utils.logging import log_step_event, log_step_failure

STEP_ORDER = {name: i + 1 for i, name in enumerate(PIPELINE_STEPS)}


def _key(job_id, filename: str) -> str:
    return f"jobs/{job_id}/{filename}"


def _as_uuid(job_id):
    return job_id if isinstance(job_id, uuid.UUID) else uuid.UUID(str(job_id))


def _get_step(db: Session, job_id, step_name: str) -> JobStep:
    step = db.query(JobStep).filter_by(job_id=job_id, step_name=step_name).first()
    if step is None:
        step = JobStep(job_id=job_id, step_name=step_name, step_order=STEP_ORDER[step_name], status="pending")
        db.add(step)
        db.commit()
        db.refresh(step)
    return step


def _get_asset(db: Session, model, job_id, asset_type):
    return db.query(model).filter_by(job_id=job_id, asset_type=asset_type).first()


def run_step(db: Session, job: Job, step_name: str, should_run: bool, fn) -> None:
    """`should_run` is recomputed from the job's *current* options_selected on
    every call, so a step previously marked `skipped` will still run if a
    later add-step turns its option on. Only `completed` is a true no-op —
    `skipped`/`failed`/`pending` are all still eligible to (re)run.
    """
    step = _get_step(db, job.id, step_name)

    if not should_run:
        if step.status != STEP_COMPLETED:
            step.status = STEP_SKIPPED
            db.commit()
            log_step_event(str(job.id), step_name, "skipped")
        return

    if step.status == STEP_COMPLETED:
        return

    job.status = step_name
    step.status = STEP_IN_PROGRESS
    step.started_at = datetime.now(timezone.utc)
    db.commit()
    log_step_event(str(job.id), step_name, "started")

    try:
        fn(db, job)
        step.status = STEP_COMPLETED
        step.completed_at = datetime.now(timezone.utc)
        db.commit()
        log_step_event(str(job.id), step_name, "completed")
    except Exception as exc:
        db.rollback()
        job = db.get(Job, job.id)
        step = _get_step(db, job.id, step_name)
        step.status = STEP_FAILED
        step.error_log = str(exc)
        job.status = "failed"
        job.error_message = f"{step_name}: {exc}"
        db.commit()
        log_step_failure(str(job.id), step_name, exc)
        raise


# --- step bodies -------------------------------------------------------


def _download_source(db: Session, job: Job) -> None:
    if job.source_type == "upload":
        original_key = job.source_storage_key
    else:
        original_key = downloader.download_from_url(job.source_url, _key(job.id, "original.mp4"))

    duration = downloader.probe_duration(original_key)
    if job.is_free_trial and duration > settings.free_trial_max_duration_seconds:
        raise ValueError(
            f"Source is {duration:.0f}s, over the {settings.free_trial_max_duration_seconds}s free-trial "
            "limit. Upgrade at /pricing to process longer videos."
        )

    db.add(VideoAsset(job_id=job.id, asset_type="original", storage_key=original_key, duration_seconds=duration))
    db.add(AudioAsset(job_id=job.id, asset_type="original_mix", storage_key=original_key))


def _enhance_video(db: Session, job: Job) -> None:
    original = _get_asset(db, VideoAsset, job.id, "original")
    gpu_orchestration.run_gpu_job("upscale", {"job_id": str(job.id)})
    output_key = upscaling.upscale_video(original.storage_key, _key(job.id, "upscaled.mp4"))
    db.add(VideoAsset(job_id=job.id, asset_type="upscaled", storage_key=output_key))


def _separate_audio(db: Session, job: Job) -> None:
    mix = _get_asset(db, AudioAsset, job.id, "original_mix")
    vocal_key, bgm_key = _key(job.id, "audio_vocal.wav"), _key(job.id, "audio_bgm.wav")
    audio_separation.separate_vocals(mix.storage_key, vocal_key, bgm_key)
    db.add(AudioAsset(job_id=job.id, asset_type="isolated_vocal", storage_key=vocal_key))
    db.add(AudioAsset(job_id=job.id, asset_type="isolated_bgm", storage_key=bgm_key))


def _transcribe_audio(db: Session, job: Job) -> None:
    vocal = _get_asset(db, AudioAsset, job.id, "isolated_vocal") or _get_asset(db, AudioAsset, job.id, "original_mix")
    segments = transcription_service.transcribe(vocal.storage_key)
    db.add(Transcript(job_id=job.id, language=None, segments=segments))


def _translate_transcript(db: Session, job: Job) -> None:
    transcript = db.query(Transcript).filter_by(job_id=job.id).first()
    segments = translation_service.translate_segments(transcript.segments, job.target_language or "en")
    db.add(Translation(job_id=job.id, target_language=job.target_language, segments=segments))


def _generate_dubbed_audio(db: Session, job: Job) -> None:
    translation = db.query(Translation).filter_by(job_id=job.id).first()
    transcript = db.query(Transcript).filter_by(job_id=job.id).first()
    segments = translation.segments if translation else transcript.segments
    output_key = dubbing.generate_dubbed_audio(
        segments, job.target_language or "en", _key(job.id, "audio_dubbed_vocal.wav")
    )
    db.add(AudioAsset(job_id=job.id, asset_type="dubbed_vocal", storage_key=output_key))


def _reassemble_audio(db: Session, job: Job) -> None:
    dubbed = _get_asset(db, AudioAsset, job.id, "dubbed_vocal")
    bgm = _get_asset(db, AudioAsset, job.id, "isolated_bgm") or _get_asset(db, AudioAsset, job.id, "original_mix")
    output_key = muxer.reassemble_audio(dubbed.storage_key, bgm.storage_key, _key(job.id, "audio_final_mix.wav"))
    db.add(AudioAsset(job_id=job.id, asset_type="final_mix", storage_key=output_key))


def _lip_sync_video(db: Session, job: Job) -> None:
    video = _get_asset(db, VideoAsset, job.id, "upscaled") or _get_asset(db, VideoAsset, job.id, "original")
    audio = _get_asset(db, AudioAsset, job.id, "dubbed_vocal")
    gpu_orchestration.run_gpu_job("lip_sync", {"job_id": str(job.id)})
    output_key = lipsync.lip_sync(video.storage_key, audio.storage_key, _key(job.id, "lip_synced.mp4"))
    db.add(VideoAsset(job_id=job.id, asset_type="lip_synced", storage_key=output_key))


def _final_mux(db: Session, job: Job) -> None:
    video = (
        _get_asset(db, VideoAsset, job.id, "lip_synced")
        or _get_asset(db, VideoAsset, job.id, "upscaled")
        or _get_asset(db, VideoAsset, job.id, "original")
    )
    audio = _get_asset(db, AudioAsset, job.id, "final_mix") or _get_asset(db, AudioAsset, job.id, "original_mix")
    captions = None
    if job.options_selected.get("captions"):
        translation = db.query(Translation).filter_by(job_id=job.id).first()
        transcript = db.query(Transcript).filter_by(job_id=job.id).first()
        captions = translation.segments if translation else (transcript.segments if transcript else None)
    output_key = muxer.final_mux(video.storage_key, audio.storage_key, _key(job.id, "final.mp4"), captions=captions)
    db.add(VideoAsset(job_id=job.id, asset_type="final", storage_key=output_key))


def _generate_preview(db: Session, job: Job) -> None:
    final = _get_asset(db, VideoAsset, job.id, "final")
    preview_key = muxer.generate_preview(final.storage_key, _key(job.id, "preview.mp4"), watermark=job.is_free_trial)
    db.add(VideoAsset(job_id=job.id, asset_type="preview", storage_key=preview_key, has_watermark=job.is_free_trial))


# --- parallel 2a/2b via a real Celery group -----------------------------


@celery_app.task(bind=True, max_retries=3, default_retry_delay=15)
def _enhance_video_task(self, job_id: str):
    db = SessionLocal()
    try:
        job = db.get(Job, _as_uuid(job_id))
        run_step(db, job, "enhancing", bool((job.options_selected or {}).get("upscale")), _enhance_video)
    finally:
        db.close()


@celery_app.task(bind=True, max_retries=3, default_retry_delay=15)
def _separate_audio_task(self, job_id: str):
    db = SessionLocal()
    try:
        job = db.get(Job, _as_uuid(job_id))
        opts = job.options_selected or {}
        needs_audio = bool(opts.get("transcript") or opts.get("translate") or opts.get("dub") or opts.get("lip_sync") or opts.get("captions"))
        run_step(db, job, "extracting_audio", needs_audio, _separate_audio)
    finally:
        db.close()


def _run_enhance_and_separate(job_id: str) -> None:
    result = group(_enhance_video_task.s(job_id), _separate_audio_task.s(job_id)).apply_async()
    result.join(disable_sync_subtasks=False)


# --- entry points --------------------------------------------------------


def process_job(job_id) -> None:
    db = SessionLocal()
    try:
        job = db.get(Job, _as_uuid(job_id))
        if job is None:
            raise ValueError(f"No such job: {job_id}")
        opts = job.options_selected or {}

        needs_translate = bool(opts.get("translate") or opts.get("dub"))
        needs_dub = bool(opts.get("dub") or opts.get("lip_sync"))
        needs_lip_sync = bool(opts.get("lip_sync"))
        needs_transcribe = bool(opts.get("transcript") or needs_translate or opts.get("captions"))

        run_step(db, job, "downloading", True, _download_source)

        # Always dispatch — each sub-task's own run_step() decides whether it
        # actually has work to do, so this stays correct even when a step that
        # was `skipped` needs to run now because add-step changed the options.
        _run_enhance_and_separate(str(job.id))
        job = db.get(Job, job.id)

        run_step(db, job, "transcribing", needs_transcribe, _transcribe_audio)
        run_step(db, job, "translating", needs_translate, _translate_transcript)
        run_step(db, job, "dubbing", needs_dub, _generate_dubbed_audio)
        run_step(db, job, "reassembling_audio", needs_dub, _reassemble_audio)
        run_step(db, job, "lip_syncing", needs_lip_sync, _lip_sync_video)
        run_step(db, job, "rendering", True, _final_mux)
        run_step(db, job, "preview_ready", True, _generate_preview)

        job.status = "awaiting_approval"
        db.commit()
        log_step_event(str(job.id), "mark_awaiting_approval", "completed")
    finally:
        db.close()


@celery_app.task(bind=True, max_retries=3, default_retry_delay=15)
def process_job_task(self, job_id: str):
    try:
        process_job(job_id)
    except Exception as exc:
        raise self.retry(exc=exc)


def enqueue_job(job_id) -> None:
    process_job_task.delay(str(job_id))


def enqueue_from_step(job_id, step_name: str) -> None:
    """Backs POST /api/jobs/{id}/add-step: resets `step_name` and everything
    downstream to `pending`, then re-runs the (idempotent) pipeline."""
    db = SessionLocal()
    try:
        start_order = STEP_ORDER[step_name]
        db.query(JobStep).filter(
            JobStep.job_id == _as_uuid(job_id), JobStep.step_order >= start_order,
        ).update({"status": "pending", "started_at": None, "completed_at": None, "error_log": None})
        job = db.get(Job, _as_uuid(job_id))
        job.status = "queued"
        db.commit()
    finally:
        db.close()
    enqueue_job(job_id)
