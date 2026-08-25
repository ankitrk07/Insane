from pydantic import BaseModel, ConfigDict


class PlanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    display_name: str
    monthly_price_usd: float
    monthly_credits: int
    overage_price_usd: float | None
