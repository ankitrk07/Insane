"""STUB. Real implementation: Wav2Lip or LatentSync, run via ComfyUI, orchestrated
via services/gpu_orchestration.py (RunPod).

Swap only the body of `lip_sync` — keep the signature: takes the (enhanced)
source video's storage key and the dubbed-vocal audio's storage key, writes a
lip-synced video to `output_key`, returns that key. For now it just copies the
input video so the pipeline has a valid asset to pass on.
"""

import time

from app.services import storage


def lip_sync(video_storage_key: str, audio_storage_key: str, output_key: str) -> str:
    time.sleep(0.05)
    storage.copy_object(video_storage_key, output_key)
    return output_key
