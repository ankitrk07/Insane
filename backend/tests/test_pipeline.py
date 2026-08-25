"""Proves the full 10-step Celery pipeline — including the 2a/2b parallel
group, option-gated skipping, and resume/idempotency — works end to end
against the stub services, with no external accounts required.

R2 calls are mocked out (storage.copy_object / put_placeholder_audio) since
real R2 credentials aren't configured in this environment; everything else
(DB writes, step sequencing, gating logic) runs for real.
"""

import uuid

import pytest

from app.models import Job, JobStep, Transcript, Translation, User, VideoAsset
from app.services import downloader, storage
from app.tasks.pipeline import process_job

ALL_STEP_NAMES = [
    "downloading", "enhancing", "extracting_audio", "transcribing", "translating",
    "dubbing", "reassembling_audio", "lip_syncing", "rendering", "preview_ready",
]


def _make_user(db, email):
    user = User(id=uuid.uuid4(), email=email, has_used_free_trial=True)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def _make_job(db, user, options, is_free_trial=False):
    job = Job(
        id=uuid.uuid4(),
        user_id=user.id,
        is_free_trial=is_free_trial,
        source_type="upload",
        source_storage_key="uploads/test/original.mp4",
        target_language="es",
        options_selected=options,
        status="queued",
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def _mock_storage(monkeypatch):
    monkeypatch.setattr(storage, "copy_object", lambda *a, **k: None)
    monkeypatch.setattr(storage, "put_placeholder_audio", lambda *a, **k: None)


def test_full_pipeline_all_options_completed(monkeypatch, db):
    _mock_storage(monkeypatch)
    user = _make_user(db, "pipeline-all@example.com")
    job = _make_job(db, user, {
        "transcript": True, "translate": True, "dub": True,
        "lip_sync": True, "upscale": True, "captions": True,
    })

    process_job(job.id)

    db.expire_all()
    job = db.get(Job, job.id)
    assert job.status == "awaiting_approval"

    steps = {s.step_name: s.status for s in db.query(JobStep).filter_by(job_id=job.id).all()}
    assert steps == {name: "completed" for name in ALL_STEP_NAMES}

    assert db.query(Transcript).filter_by(job_id=job.id).count() == 1
    assert db.query(Translation).filter_by(job_id=job.id).count() == 1
    assert db.query(VideoAsset).filter_by(job_id=job.id, asset_type="final").count() == 1
    assert db.query(VideoAsset).filter_by(job_id=job.id, asset_type="preview").count() == 1
    assert db.query(VideoAsset).filter_by(job_id=job.id, asset_type="lip_synced").count() == 1


def test_pipeline_skips_unselected_options(monkeypatch, db):
    _mock_storage(monkeypatch)
    user = _make_user(db, "pipeline-minimal@example.com")
    job = _make_job(db, user, {
        "transcript": False, "translate": False, "dub": False,
        "lip_sync": False, "upscale": False, "captions": False,
    })

    process_job(job.id)

    db.expire_all()
    job = db.get(Job, job.id)
    assert job.status == "awaiting_approval"

    steps = {s.step_name: s.status for s in db.query(JobStep).filter_by(job_id=job.id).all()}
    for skipped in ("enhancing", "extracting_audio", "transcribing", "translating", "dubbing", "lip_syncing"):
        assert steps[skipped] == "skipped", skipped
    assert steps["downloading"] == "completed"
    assert steps["rendering"] == "completed"
    assert steps["preview_ready"] == "completed"


def test_pipeline_resume_does_not_redo_completed_steps(monkeypatch, db):
    _mock_storage(monkeypatch)
    calls = {"n": 0}
    monkeypatch.setattr(downloader, "download_from_url", lambda *a, **k: (calls.__setitem__("n", calls["n"] + 1), "x")[1])

    user = _make_user(db, "pipeline-retry@example.com")
    job = _make_job(db, user, {"transcript": True, "upscale": True, "translate": False, "dub": False, "lip_sync": False, "captions": False})

    process_job(job.id)
    db.expire_all()
    assert db.get(Job, job.id).status == "awaiting_approval"

    # Simulate a retry of the whole task (e.g. Celery re-delivering after a
    # transient failure) — every step should no-op since all are terminal.
    process_job(job.id)
    db.expire_all()

    completed_at_first = {
        s.step_name: s.completed_at
        for s in db.query(JobStep).filter_by(job_id=job.id).all()
    }
    process_job(job.id)
    db.expire_all()
    completed_at_second = {
        s.step_name: s.completed_at
        for s in db.query(JobStep).filter_by(job_id=job.id).all()
    }
    assert completed_at_first == completed_at_second


def test_free_trial_over_duration_cap_fails_job(monkeypatch, db):
    _mock_storage(monkeypatch)
    monkeypatch.setattr(downloader, "probe_duration", lambda key: 400.0)

    user = User(id=uuid.uuid4(), email="trial-cap@example.com", has_used_free_trial=False)
    db.add(user)
    db.commit()
    job = _make_job(db, user, {}, is_free_trial=True)

    # The pipeline re-raises after recording the failure, so Celery's own
    # retry/failure bookkeeping (process_job_task) sees it — the job/job_step
    # rows are what the test asserts on, not a clean return.
    with pytest.raises(ValueError, match="free-trial"):
        process_job(job.id)

    db.expire_all()
    job = db.get(Job, job.id)
    assert job.status == "failed"
    assert "free-trial" in job.error_message

    steps = {s.step_name: s.status for s in db.query(JobStep).filter_by(job_id=job.id).all()}
    assert steps["downloading"] == "failed"


def test_add_step_reruns_from_that_step_only(monkeypatch, db):
    _mock_storage(monkeypatch)
    from app.tasks.pipeline import enqueue_from_step

    user = _make_user(db, "pipeline-addstep@example.com")
    job = _make_job(db, user, {"transcript": True, "translate": False, "dub": False, "lip_sync": False, "upscale": False, "captions": False})
    process_job(job.id)
    db.expire_all()
    assert db.get(Job, job.id).status == "awaiting_approval"

    download_step_before = db.query(JobStep).filter_by(job_id=job.id, step_name="downloading").first()
    completed_at_before = download_step_before.completed_at

    # User adds lip-sync after the preview — options_selected must flip and
    # only lip_syncing/rendering/preview_ready should re-run.
    job.options_selected = {**job.options_selected, "dub": True, "lip_sync": True}
    db.commit()
    enqueue_from_step(job.id, "lip_syncing")

    db.expire_all()
    job = db.get(Job, job.id)
    assert job.status == "awaiting_approval"
    assert db.query(VideoAsset).filter_by(job_id=job.id, asset_type="lip_synced").count() == 1

    download_step_after = db.query(JobStep).filter_by(job_id=job.id, step_name="downloading").first()
    assert download_step_after.completed_at == completed_at_before
