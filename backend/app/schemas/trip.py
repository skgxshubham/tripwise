from datetime import date

from pydantic import BaseModel, Field, model_validator

from app.schemas.budget import BudgetResponse

class TripRequest(BaseModel):
    origin: str
    destination: str
    start_date: date
    end_date: date
    travellers: int = Field(gt=0)
    budget_per_person: int = Field(gt=0)
    transport_mode: str = "bus"
    accommodation_type: str = "budget"
    interests: list[str] = []
    travel_pace: str = "relaxed"

    @model_validator(mode="after")
    def check_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("end_date must not be before start_date")
        return self

class Activity(BaseModel):
    attraction_id: str
    note: str

class DayPlan(BaseModel):
    day: int
    title: str
    activities: list[Activity]

class Itinerary(BaseModel):
    days: list[DayPlan]

class PlanResponse(Itinerary):
    warnings: list[str]
    budget: BudgetResponse