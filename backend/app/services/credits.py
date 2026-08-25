"""Real implementation — the job-creation eligibility check from spec Section 7,
branches 1-4, in order. Not stubbed: this is our own business logic, not a
third-party integration.
"""

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.models import Plan, Subscription, User


@dataclass
class EligibilityResult:
    allowed: bool
    is_free_trial: bool = False
    charge_credit: bool = False
    requires_overage_payment: bool = False
    overage_amount_usd: float | None = None
    reason: str | None = None


def get_active_subscription(db: Session, user_id) -> Subscription | None:
    return (
        db.query(Subscription)
        .filter(Subscription.user_id == user_id, Subscription.status == "active")
        .order_by(Subscription.current_period_end.desc())
        .first()
    )


def check_job_eligibility(db: Session, user: User) -> EligibilityResult:
    # 1. Unused free trial always wins first.
    if not user.has_used_free_trial:
        return EligibilityResult(allowed=True, is_free_trial=True)

    subscription = get_active_subscription(db, user.id)

    # 2. Active subscription with credits left.
    if subscription and subscription.credits_remaining > 0:
        return EligibilityResult(allowed=True, charge_credit=True)

    # 3. Active subscription, no credits left, but overage is enabled on the plan.
    if subscription and subscription.credits_remaining <= 0:
        plan = db.get(Plan, subscription.plan_id)
        if plan and plan.overage_price_usd is not None:
            return EligibilityResult(
                allowed=True,
                requires_overage_payment=True,
                overage_amount_usd=float(plan.overage_price_usd),
            )
        return EligibilityResult(
            allowed=False,
            reason="You're out of credits and overage isn't available on your plan. Upgrade at /pricing.",
        )

    # 4. No trial left, no active subscription at all.
    return EligibilityResult(
        allowed=False,
        reason="No active subscription and your free trial is used. Choose a plan at /pricing.",
    )
