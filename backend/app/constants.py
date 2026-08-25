"""Shared enums (plain strings, not DB-native enums, to keep SQLite/Postgres portable)."""

# jobs.status
JOB_STATUSES = [
    "queued", "downloading", "enhancing", "extracting_audio", "transcribing",
    "translating", "dubbing", "reassembling_audio", "lip_syncing", "rendering",
    "preview_ready", "awaiting_approval", "finalizing", "completed", "failed",
]

# job_steps.step_name, in pipeline order — mirrors the process_job task list.
PIPELINE_STEPS = [
    "downloading",       # 1. download_source
    "enhancing",         # 2a. enhance_video (parallel w/ 2b)
    "extracting_audio",  # 2b. separate_audio (parallel w/ 2a)
    "transcribing",      # 3. transcribe_audio
    "translating",       # 4. translate_transcript
    "dubbing",           # 5. generate_dubbed_audio
    "reassembling_audio",  # 6. reassemble_audio
    "lip_syncing",        # 7. lip_sync_video
    "rendering",           # 8. final_mux
    "preview_ready",       # 9. generate_preview
]

# job_steps.status
STEP_PENDING = "pending"
STEP_IN_PROGRESS = "in_progress"
STEP_COMPLETED = "completed"
STEP_SKIPPED = "skipped"
STEP_FAILED = "failed"

# video_assets.asset_type
VIDEO_ASSET_TYPES = ["original", "upscaled", "lip_synced", "preview", "final"]

# audio_assets.asset_type
AUDIO_ASSET_TYPES = ["original_mix", "isolated_vocal", "isolated_bgm", "dubbed_vocal", "final_mix"]

# subscriptions.status
SUBSCRIPTION_STATUSES = ["active", "canceled", "past_due"]

# credit_transactions.reason
CREDIT_REASONS = ["job_processed", "monthly_renewal", "overage_purchase", "refund"]
