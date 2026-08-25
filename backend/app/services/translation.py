"""STUB. Real implementation: Claude API.

Swap only the body of `translate_segments` — keep the signature: takes the
source-language segments (same shape produced by services/transcription.py)
plus a target language code, returns segments in the same shape, translated.
"""

import time


def translate_segments(segments: list[dict], target_language: str) -> list[dict]:
    """Returns segments in the same [{"text","start_ms","end_ms"}, ...] shape."""
    time.sleep(0.05)
    return [
        {**segment, "text": f"[TRANSLATED:{target_language}] {segment['text']}"}
        for segment in segments
    ]
