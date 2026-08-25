"""STUB. Real implementation: faster-whisper (self-hosted) or the Whisper API.

Swap only the body of `transcribe` — the signature is what the real tool must
satisfy: given the key of an isolated-vocal audio file in object storage, return
timestamped segments in the exact shape the `transcripts.segments` JSONB column
expects.
"""

import time


def transcribe(audio_storage_key: str, source_language: str | None = None) -> list[dict]:
    """Returns [{"text": str, "start_ms": int, "end_ms": int}, ...]."""
    time.sleep(0.05)
    return [
        {"text": "[STUB TRANSCRIPT] This is a placeholder line one.", "start_ms": 0, "end_ms": 2000},
        {"text": "[STUB TRANSCRIPT] This is a placeholder line two.", "start_ms": 2000, "end_ms": 4200},
        {"text": "[STUB TRANSCRIPT] This is a placeholder line three.", "start_ms": 4200, "end_ms": 6000},
    ]
