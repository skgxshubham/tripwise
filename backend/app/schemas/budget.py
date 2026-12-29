from decimal import Decimal
from pydantic import BaseModel, Field

class BudgetRequest(BaseModel):
    origin: str
    destination: str
    travellers: int = Field(gt=0)
    days: int = Field(gt=0)
    transport_mode: str
    accommodation_type: str

class BudgetResponse(BaseModel):
    transport_cost: Decimal
    accommodation_cost: Decimal
    food_cost: Decimal
    local_transport_cost: Decimal
    activity_cost: Decimal
    total_cost: Decimal
    per_person_cost: Decimal
    currency: str = "INR"
    assumptions: list[str]