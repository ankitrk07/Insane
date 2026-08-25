import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.deps import get_current_user
from app.models import CreditTransaction, Plan, Subscription, User
from app.schemas.billing import CheckoutRequest, CheckoutResponse
from app.schemas.job import JobCreate
from app.services import credits as credits_service
from app.services import payments
from app.services.job_creation import create_job_row
from app.tasks.pipeline import enqueue_job

router = APIRouter(prefix="/api/billing", tags=["billing"])


@router.post("/checkout", response_model=CheckoutResponse)
def create_checkout(body: CheckoutRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """No Razorpay equivalent of Stripe's hosted Checkout page: this creates the
    customer + subscription server-side and hands the frontend a subscription
    id to open with Razorpay's client-side Checkout modal (checkout.js). The
    subscription only becomes 'active' in our DB once the webhook confirms it."""
    plan = db.get(Plan, body.plan_id)
    if plan is None:
        raise HTTPException(404, f"Unknown plan: {body.plan_id}")

    razorpay_customer_id = payments.get_or_create_customer(user)
    if user.razorpay_customer_id != razorpay_customer_id:
        user.razorpay_customer_id = razorpay_customer_id
        db.commit()

    subscription = payments.create_subscription(razorpay_customer_id, body.plan_id)
    return CheckoutResponse(
        razorpay_subscription_id=subscription["id"],
        razorpay_key_id=settings.razorpay_key_id,
        plan_id=body.plan_id,
    )


@router.post("/cancel")
def cancel_subscription(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Not in the spec's literal endpoint list — added because Razorpay has no
    hosted customer-portal equivalent to self-serve cancellation with (plan
    deviation #2). Upgrade/downgrade reuse POST /api/billing/checkout with a
    different plan_id."""
    sub = credits_service.get_active_subscription(db, user.id)
    if not sub or not sub.razorpay_subscription_id:
        raise HTTPException(404, "No active subscription to cancel")
    payments.cancel_subscription(sub.razorpay_subscription_id)
    sub.status = "canceled"
    db.commit()
    return {"status": "canceled"}


@router.post("/webhook")
async def razorpay_webhook(request: Request, db: Session = Depends(get_db)):
    raw_body = await request.body()
    signature = request.headers.get("X-Razorpay-Signature", "")
    if not payments.verify_webhook_signature(raw_body, signature):
        raise HTTPException(400, "Invalid webhook signature")

    event = json.loads(raw_body)
    event_type = event.get("event")
    payload = event.get("payload", {})

    if event_type in ("subscription.activated", "subscription.charged"):
        _handle_subscription_active(db, payload)
    elif event_type == "subscription.cancelled":
        _handle_subscription_cancelled(db, payload)
    elif event_type == "payment.captured":
        _handle_payment_captured(db, payload)

    return {"status": "ok"}


def _handle_subscription_active(db: Session, payload: dict) -> None:
    entity = payload.get("subscription", {}).get("entity", {})
    razorpay_subscription_id = entity.get("id")
    notes = entity.get("notes", {})
    internal_plan_id = notes.get("internal_plan_id")
    razorpay_customer_id = notes.get("internal_customer_id")
    if not (razorpay_subscription_id and internal_plan_id and razorpay_customer_id):
        return

    user = db.query(User).filter_by(razorpay_customer_id=razorpay_customer_id).first()
    plan = db.get(Plan, internal_plan_id)
    if not user or not plan:
        return

    sub = db.query(Subscription).filter_by(razorpay_subscription_id=razorpay_subscription_id).first()
    if sub is None:
        sub = Subscription(user_id=user.id, plan_id=plan.id, razorpay_subscription_id=razorpay_subscription_id)
        db.add(sub)

    sub.status = "active"
    sub.plan_id = plan.id
    sub.credits_remaining = plan.monthly_credits
    period_end = entity.get("current_end")
    period_start = entity.get("current_start")
    if period_start:
        sub.current_period_start = datetime.fromtimestamp(period_start, tz=timezone.utc)
    if period_end:
        sub.current_period_end = datetime.fromtimestamp(period_end, tz=timezone.utc)
    db.flush()

    db.add(CreditTransaction(
        user_id=user.id, job_id=None, amount=plan.monthly_credits, reason="monthly_renewal",
    ))
    db.commit()


def _handle_subscription_cancelled(db: Session, payload: dict) -> None:
    entity = payload.get("subscription", {}).get("entity", {})
    razorpay_subscription_id = entity.get("id")
    sub = db.query(Subscription).filter_by(razorpay_subscription_id=razorpay_subscription_id).first()
    if sub:
        sub.status = "canceled"
        db.commit()


def _handle_payment_captured(db: Session, payload: dict) -> None:
    """Only overage one-time Orders reach here (subscription renewals are
    handled by subscription.charged) — see services/payments.create_overage_order."""
    entity = payload.get("payment", {}).get("entity", {})
    notes = entity.get("notes", {})
    if notes.get("reason") != "overage_purchase":
        return

    job_spec = json.loads(notes["job_spec"])
    user_id = job_spec.pop("user_id")
    user = db.get(User, user_id)
    if user is None:
        return

    body = JobCreate.model_validate(job_spec)
    job = create_job_row(db, user, body, is_free_trial=False, charge_credit=False)
    db.add(CreditTransaction(user_id=user.id, job_id=job.id, amount=0, reason="overage_purchase"))
    db.commit()
    enqueue_job(job.id)
