from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import CreditTransaction, Plan, User
from app.schemas.billing import CreditsOut, CreditTransactionOut
from app.services import credits as credits_service

router = APIRouter(prefix="/api/account", tags=["account"])


@router.get("/credits", response_model=CreditsOut)
def get_credits(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sub = credits_service.get_active_subscription(db, user.id)
    plan = db.get(Plan, sub.plan_id) if sub else None
    return CreditsOut(
        has_used_free_trial=user.has_used_free_trial,
        plan_id=plan.id if plan else None,
        plan_display_name=plan.display_name if plan else None,
        credits_remaining=sub.credits_remaining if sub else None,
        subscription_status=sub.status if sub else None,
        current_period_end=sub.current_period_end if sub else None,
    )


@router.get("/history", response_model=list[CreditTransactionOut])
def get_history(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return (
        db.query(CreditTransaction)
        .filter_by(user_id=user.id)
        .order_by(CreditTransaction.created_at.desc())
        .all()
    )
