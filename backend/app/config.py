from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Database — defaults to local SQLite so the app runs with zero external
    # accounts. Point at Supabase Postgres via env var to go live; no code
    # changes needed either way (models use portable SQLAlchemy types).
    database_url: str = "sqlite:///./dev.db"

    # Redis / Celery
    redis_url: str | None = None
    celery_task_always_eager: bool = False

    # Supabase Auth
    supabase_jwt_secret: str = "dev-secret-change-me"
    supabase_url: str | None = None

    # Cloudflare R2
    r2_account_id: str | None = None
    r2_access_key_id: str | None = None
    r2_secret_access_key: str | None = None
    r2_bucket_name: str = "video-localization"
    r2_endpoint_url: str | None = None

    # Razorpay
    razorpay_key_id: str | None = None
    razorpay_key_secret: str | None = None
    razorpay_webhook_secret: str | None = None
    razorpay_plan_id_starter: str | None = None
    razorpay_plan_id_growth: str | None = None
    razorpay_plan_id_agency: str | None = None

    cors_origins: list[str] = ["http://localhost:3000"]

    # Business rules
    free_trial_max_duration_seconds: int = 300
    free_trial_max_upload_bytes: int = 500 * 1024 * 1024
    paid_max_upload_bytes: int = 5 * 1024 * 1024 * 1024
    upload_presign_expiry_seconds: int = 900
    download_presign_expiry_seconds: int = 3600

    # Rate limiting on POST /api/jobs
    job_create_limit_per_ip: int = 10
    job_create_limit_per_user: int = 20
    job_create_limit_window_seconds: int = 3600


settings = Settings()
