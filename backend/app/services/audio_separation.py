"""STUB. Real implementation: Demucs (vocal/BGM source separation).

Swap only the body of `separate_vocals` — keep the signature: takes the mixed
source audio's storage key, writes an isolated-vocal track to `vocal_key` and
an isolated-BGM/SFX track to `bgm_key`, returns both keys. For now both are
copies of the input.
"""

import time

from app.services import storage


def separate_vocals(input_audio_key: str, vocal_key: str, bgm_key: str) -> tuple[str, str]:
    time.sleep(0.05)
    storage.copy_object(input_audio_key, vocal_key)
    storage.copy_object(input_audio_key, bgm_key)
    return vocal_key, bgm_key
