from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Plan
from app.schemas.plan import PlanOut

router = APIRouter(prefix="/api/plans", tags=["plans"])


@router.get("", response_model=list[PlanOut])
def list_plans(db: Session = Depends(get_db)):
    """Public — powers the pricing page. Reads live from the DB, not hardcoded,
    so prices can change without a redeploy."""
    return db.query(Plan).order_by(Plan.monthly_price_usd.asc()).all()
