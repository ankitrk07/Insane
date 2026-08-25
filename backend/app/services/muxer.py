"""STUB. Real implementation: FFmpeg — mixing audio tracks with timestamp
alignment, muxing final video+audio (with optional caption burn-in), and
transcoding a low-res watermarked preview.

Swap only the function bodies — keep the signatures.
"""

import time

from app.services import storage


def reassemble_audio(dubbed_vocal_key: str, bgm_key: str, output_key: str) -> str:
    """Merges the dubbed vocal track with the original BGM/SFX track."""
    time.sleep(0.05)
    storage.copy_object(dubbed_vocal_key, output_key)
    return output_key


def final_mux(video_key: str, audio_key: str, output_key: str, captions: list[dict] | None = None) -> str:
    """Combines the final video track and final audio mix; optionally burns in
    captions (a segments list, same shape as transcripts/translations) if the
    `captions` processing option was selected."""
    time.sleep(0.05)
    storage.copy_object(video_key, output_key)
    return output_key


def generate_preview(final_video_key: str, preview_key: str, watermark: bool) -> str:
    """Low-res transcode of the final video, with a watermark overlay burned in
    when `watermark=True` (i.e. the job is a free trial)."""
    time.sleep(0.05)
    storage.copy_object(final_video_key, preview_key)
    return preview_key
