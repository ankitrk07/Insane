"""Covers all four branches of the job-creation eligibility check from spec
Section 7: unused trial -> active credits -> overage -> reject.
"""

import uuid

from app.models import Plan, Subscription, User
from app.services.credits import check_job_eligibility


def _user(db, **overrides):
    defaults = dict(id=uuid.uuid4(), email=f"{uuid.uuid4()}@example.com", has_used_free_trial=False)
    defaults.update(overrides)
    user = User(**defaults)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def test_branch1_unused_free_trial_allowed(db):
    user = _user(db, has_used_free_trial=False)
    result = check_job_eligibility(db, user)
    assert result.allowed
    assert result.is_free_trial
    assert not result.charge_credit


def test_branch2_active_subscription_with_credits(db):
    user = _user(db, has_used_free_trial=True)
    db.add(Subscription(id=uuid.uuid4(), user_id=user.id, plan_id="starter", status="active", credits_remaining=5))
    db.commit()

    result = check_job_eligibility(db, user)
    assert result.allowed
    assert result.charge_credit
    assert not result.is_free_trial
    assert not result.requires_overage_payment


def test_branch3_no_credits_overage_available(db):
    user = _user(db, has_used_free_trial=True)
    db.add(Subscription(id=uuid.uuid4(), user_id=user.id, plan_id="starter", status="active", credits_remaining=0))
    db.commit()

    result = check_job_eligibility(db, user)
    assert result.allowed
    assert result.requires_overage_payment
    assert result.overage_amount_usd == 3.0


def test_branch3b_no_credits_overage_disabled_rejected(db):
    db.add(Plan(id="no-overage-plan", display_name="NoOveragePlan", monthly_price_usd=9, monthly_credits=1, overage_price_usd=None))
    db.commit()

    user = _user(db, has_used_free_trial=True)
    db.add(Subscription(id=uuid.uuid4(), user_id=user.id, plan_id="no-overage-plan", status="active", credits_remaining=0))
    db.commit()

    result = check_job_eligibility(db, user)
    assert not result.allowed
    assert "overage" in result.reason.lower()


def test_branch4_no_subscription_no_trial_rejected(db):
    user = _user(db, has_used_free_trial=True)
    result = check_job_eligibility(db, user)
    assert not result.allowed
    assert "pricing" in result.reason.lower()


def test_canceled_subscription_is_ignored(db):
    user = _user(db, has_used_free_trial=True)
    db.add(Subscription(id=uuid.uuid4(), user_id=user.id, plan_id="starter", status="canceled", credits_remaining=10))
    db.commit()

    result = check_job_eligibility(db, user)
    assert not result.allowed
