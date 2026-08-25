"""STUB. Real implementation: Real-ESRGAN, run as a ComfyUI node or standalone,
orchestrated via services/gpu_orchestration.py (RunPod).

Swap only the body of `upscale_video` — keep the signature: takes the input
video's storage key, writes an upscaled video to `output_key`, returns that key.
For now it just copies the input so the pipeline has a valid asset to pass on.
"""

import time

from app.services import storage


def upscale_video(input_storage_key: str, output_key: str) -> str:
    time.sleep(0.05)
    storage.copy_object(input_storage_key, output_key)
    return output_key
