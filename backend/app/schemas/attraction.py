from decimal import Decimal
from pydantic import BaseModel

class Attraction(BaseModel):
    id: str
    destination: str
    name: str
    category: str
    tags: list[str]
    duration_hours: float
    estimated_cost: Decimal
    crowd_level: str
    source: str