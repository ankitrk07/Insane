"""STUB. Real implementation: submit a job to a RunPod serverless endpoint
(ComfyUI workflow for Real-ESRGAN or Wav2Lip/LatentSync) and poll until done.

Triggered from the `enhancing` and `lip_syncing` pipeline steps, before the
corresponding services/upscaling.py or services/lipsync.py call that produces
the actual asset. Swap only the body of `run_gpu_job` — keep the signature.
"""

import time


def run_gpu_job(job_type: str, payload: dict) -> dict:
    """Simulates RunPod queue + GPU processing latency, returns a status dict."""
    time.sleep(0.1)
    return {"status": "success", "job_type": job_type}
