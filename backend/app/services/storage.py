"""Real implementation — Cloudflare R2 (S3-compatible) via boto3. Not stubbed:
file upload/download always goes directly browser<->R2 via presigned URLs, and
that flow is exercised at build time, not swapped in later.

Requires R2_ACCOUNT_ID / R2_ACCESS_KEY_ID / R2_SECRET_ACCESS_KEY / R2_ENDPOINT_URL
to be set (see .env.example) — calls will raise if they're missing. Tests that
exercise the pipeline mock this module out rather than hitting real R2.
"""

import boto3
from botocore.client import Config

from app.config import settings


def _client():
    return boto3.client(
        "s3",
        endpoint_url=settings.r2_endpoint_url,
        aws_access_key_id=settings.r2_access_key_id,
        aws_secret_access_key=settings.r2_secret_access_key,
        config=Config(signature_version="s3v4"),
        region_name="auto",
    )


def presign_put(storage_key: str, content_type: str, expires_in: int | None = None) -> str:
    return _client().generate_presigned_url(
        "put_object",
        Params={"Bucket": settings.r2_bucket_name, "Key": storage_key, "ContentType": content_type},
        ExpiresIn=expires_in or settings.upload_presign_expiry_seconds,
    )


def presign_get(storage_key: str, expires_in: int | None = None) -> str:
    return _client().generate_presigned_url(
        "get_object",
        Params={"Bucket": settings.r2_bucket_name, "Key": storage_key},
        ExpiresIn=expires_in or settings.download_presign_expiry_seconds,
    )


def object_exists(storage_key: str) -> bool:
    try:
        _client().head_object(Bucket=settings.r2_bucket_name, Key=storage_key)
        return True
    except Exception:
        return False


def copy_object(source_key: str, dest_key: str) -> None:
    """Used by stub processing services to fabricate an output asset from an
    input one, standing in for a real transform that hasn't been wired up yet."""
    client = _client()
    client.copy_object(
        Bucket=settings.r2_bucket_name,
        CopySource={"Bucket": settings.r2_bucket_name, "Key": source_key},
        Key=dest_key,
    )


def put_placeholder_audio(dest_key: str) -> None:
    """Used by services/dubbing.py to fabricate a placeholder audio asset."""
    _client().put_object(Bucket=settings.r2_bucket_name, Key=dest_key, Body=b"", ContentType="audio/wav")
