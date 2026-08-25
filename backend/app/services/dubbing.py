"""STUB. Real implementation: ElevenLabs API (voice cloning + TTS per segment).

Swap only the body of `generate_dubbed_audio` — keep the signature: takes
translated segments + a target language + an optional reference-voice audio
key (for voice cloning), writes a dubbed vocal track to `output_key` in object
storage, and returns that key.
"""

import time

from app.services import storage


def generate_dubbed_audio(
    translated_segments: list[dict],
    target_language: str,
    output_key: str,
    reference_voice_key: str | None = None,
) -> str:
    time.sleep(0.05)
    storage.put_placeholder_audio(output_key)
    return output_key
