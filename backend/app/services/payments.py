"""Real implementation — Razorpay. Not stubbed: billing is wired for real from
day one (only the API keys are placeholders until you create a test-mode
Razorpay account).

Razorpay has no Stripe-Checkout/Portal equivalent, so the integration shape
differs from the spec's literal Stripe wording (see plan deviations #2-#4):
- `create_subscription` returns a subscription id the frontend opens with
  Razorpay's client-side Checkout modal (checkout.js), not a redirect URL.
- Local plan ids ('starter'/'growth'/'agency') map to Razorpay Plan ids via
  env vars, not a new DB column.
- Overage is a one-time Order; the job spec is round-tripped through the
  order's `notes` so the webhook handler can create the job once payment is
  captured (see routers/billing.py).
"""

import json

import razorpay

from app.config import settings

PLAN_ID_MAP = {
    "starter": settings.razorpay_plan_id_starter,
    "growth": settings.razorpay_plan_id_growth,
    "agency": settings.razorpay_plan_id_agency,
}


def _client() -> razorpay.Client:
    return razorpay.Client(auth=(settings.razorpay_key_id, settings.razorpay_key_secret))


def get_or_create_customer(user) -> str:
    if user.razorpay_customer_id:
        return user.razorpay_customer_id
    customer = _client().customer.create({"name": user.name or user.email, "email": user.email})
    return customer["id"]


def create_subscription(razorpay_customer_id: str, plan_id: str) -> dict:
    razorpay_plan_id = PLAN_ID_MAP.get(plan_id)
    if not razorpay_plan_id:
        raise ValueError(f"No RAZORPAY_PLAN_ID_* configured for plan '{plan_id}'")
    return _client().subscription.create({
        "plan_id": razorpay_plan_id,
        "customer_notify": 1,
        "total_count": 12,
        "notes": {"internal_plan_id": plan_id, "internal_customer_id": razorpay_customer_id},
    })


def cancel_subscription(razorpay_subscription_id: str) -> dict:
    return _client().subscription.cancel(razorpay_subscription_id)


def create_overage_order(amount_usd: float, job_spec: dict) -> dict:
    """job_spec is the pending JobCreate payload (small dict) — the webhook
    reads it back out of the order's notes to create the job once paid."""
    return _client().order.create({
        "amount": int(round(amount_usd * 100)),
        "currency": "USD",
        "notes": {"reason": "overage_purchase", "job_spec": json.dumps(job_spec)},
    })


def verify_webhook_signature(payload: bytes, signature: str) -> bool:
    try:
        _client().utility.verify_webhook_signature(
            payload.decode(), signature, settings.razorpay_webhook_secret,
        )
        return True
    except Exception:
        return False
