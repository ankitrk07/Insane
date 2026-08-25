from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String, Uuid

from app.models.base import Base, gen_uuid, utcnow


class Plan(Base):
    """Seed data, not user-editable. Seeded by alembic/versions/0001_init.py."""

    __tablename__ = "plans"

    id = Column(String, primary_key=True)  # 'starter' | 'growth' | 'agency'
    display_name = Column(String, nullable=False)
    monthly_price_usd = Column(Numeric(10, 2), nullable=False)
    monthly_credits = Column(Integer, nullable=False)
    overage_price_usd = Column(Numeric(10, 2), nullable=True)


class Subscription(Base):
    __tablename__ = "subscriptions"

    id = Column(Uuid, primary_key=True, default=gen_uuid)
    user_id = Column(Uuid, ForeignKey("users.id"), nullable=False)
    plan_id = Column(String, ForeignKey("plans.id"), nullable=False)
    status = Column(String, nullable=False, default="active")  # active|canceled|past_due
    credits_remaining = Column(Integer, nullable=False, default=0)
    current_period_start = Column(DateTime(timezone=True), nullable=True)
    current_period_end = Column(DateTime(timezone=True), nullable=True)
    # Deviation from the spec's `stripe_subscription_id`: this build targets Razorpay.
    razorpay_subscription_id = Column(String, nullable=True)


class CreditTransaction(Base):
    """Immutable log of credit usage, for billing disputes/audits."""

    __tablename__ = "credit_transactions"

    id = Column(Uuid, primary_key=True, default=gen_uuid)
    user_id = Column(Uuid, ForeignKey("users.id"), nullable=False)
    job_id = Column(Uuid, ForeignKey("jobs.id"), nullable=True)
    amount = Column(Integer, nullable=False)  # negative=usage, positive=renewal/refund
    reason = Column(String, nullable=False)  # job_processed|monthly_renewal|overage_purchase|refund
    created_at = Column(DateTime(timezone=True), default=utcnow)
