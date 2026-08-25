import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CheckoutRequest(BaseModel):
    plan_id: str


class CheckoutResponse(BaseModel):
    razorpay_subscription_id: str
    razorpay_key_id: str
    plan_id: str


class CreditsOut(BaseModel):
    has_used_free_trial: bool
    plan_id: str | None
    plan_display_name: str | None
    credits_remaining: int | None
    subscription_status: str | None
    current_period_end: datetime | None


class CreditTransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    job_id: uuid.UUID | None
    amount: int
    reason: str
    created_at: datetime
