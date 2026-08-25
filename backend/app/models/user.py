from sqlalchemy import Boolean, Column, DateTime, String, Uuid

from app.models.base import Base, gen_uuid, utcnow


class User(Base):
    """Mirrors Supabase auth.users, extended with app-specific fields.

    Rows are created lazily on first authenticated request (see app/deps.py) —
    Supabase owns signup/login, we just upsert a shadow row keyed by the same id.
    """

    __tablename__ = "users"

    id = Column(Uuid, primary_key=True, default=gen_uuid)
    email = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    has_used_free_trial = Column(Boolean, nullable=False, default=False)
    # Deviation from the spec's `stripe_customer_id`: this build targets Razorpay.
    razorpay_customer_id = Column(String, nullable=True)
