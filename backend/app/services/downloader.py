"""STUB (URL branch only). Real implementation: yt-dlp, downloading the source
URL to a temp file and uploading it to R2 under `dest_storage_key`.

For `source_type='upload'`, no download happens — the job's
`source_storage_key` already points at the object the browser uploaded
directly to R2 (see routers/uploads.py); this module is not involved there.

`probe_duration` is also a stub — the real implementation runs ffprobe against
the downloaded/uploaded object. It backs a real (non-stubbed) business rule:
the free-trial 5-minute source-duration cap, enforced in tasks/pipeline.py.
"""

import time


def download_from_url(source_url: str, dest_storage_key: str) -> str:
    time.sleep(0.05)
    return dest_storage_key


def probe_duration(storage_key: str) -> float:
    """Returns duration in seconds."""
    return 60.0
