"""Points the app at an isolated SQLite file (not dev.db) and forces Celery
into eager mode, so the whole suite runs synchronously with zero external
accounts — no Postgres, no Redis, no Supabase/R2/Razorpay credentials."""

import os

os.environ["DATABASE_URL"] = "sqlite:///./test.db"
os.environ["CELERY_TASK_ALWAYS_EAGER"] = "true"
os.environ["SUPABASE_JWT_SECRET"] = "test-secret"

import pytest

from app.database import Base, SessionLocal, engine
from app.models import Plan

TEST_DB_PATH = os.path.join(os.path.dirname(__file__), "..", "test.db")


@pytest.fixture(scope="session", autouse=True)
def _setup_db():
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)
    Base.metadata.create_all(engine)

    session = SessionLocal()
    session.add_all([
        Plan(id="starter", display_name="Starter", monthly_price_usd=19, monthly_credits=10, overage_price_usd=3),
        Plan(id="growth", display_name="Growth", monthly_price_usd=49, monthly_credits=40, overage_price_usd=2),
        Plan(id="agency", display_name="Agency", monthly_price_usd=149, monthly_credits=150, overage_price_usd=1.5),
    ])
    session.commit()
    session.close()

    yield

    engine.dispose()
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)


@pytest.fixture
def db():
    session = SessionLocal()
    yield session
    session.close()
