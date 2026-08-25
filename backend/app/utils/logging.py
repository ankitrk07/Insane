"""Structured-enough logging for job step failures, per spec Section 8: every
failure must carry job_id, step_name, and the error without needing to
reproduce it.
"""

import logging
import sys

logger = logging.getLogger("video_pipeline")
if not logger.handlers:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)


def log_step_failure(job_id: str, step_name: str, error: Exception) -> None:
    logger.error("job_id=%s step=%s error=%s", job_id, step_name, repr(error))


def log_step_event(job_id: str, step_name: str, event: str) -> None:
    logger.info("job_id=%s step=%s event=%s", job_id, step_name, event)
