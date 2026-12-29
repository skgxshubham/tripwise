import json
from decimal import Decimal
from math import ceil
from pathlib import Path

from app.schemas.budget import BudgetRequest, BudgetResponse

PRICING_FILE = Path(__file__).resolve().parents[3] / "data" / "pricing.json"

def estimate_budget(req: BudgetRequest) -> BudgetResponse:
    prices = json.loads(PRICING_FILE.read_text(encoding="utf-8"))
    origin, destination = req.origin.lower(), req.destination.lower()
    try:
        fare = Decimal(prices["transport_one_way"][f"{origin}-{destination}"][req.transport_mode])
        room = Decimal(prices["room_per_night"][destination][req.accommodation_type])
        daily = prices["per_person_per_day"][destination]
    except KeyError as missing:
        raise ValueError(f"No price data for {missing}")

    person_days = req.travellers * req.days
    costs = {
        "transport_cost": fare * 2 * req.travellers,
        "accommodation_cost": room * ceil(req.travellers / 2) * (req.days - 1),
        "food_cost": Decimal(daily["food"]) * person_days,
        "local_transport_cost": Decimal(daily["local_transport"]) * person_days,
        "activity_cost": Decimal(daily["activities"]) * person_days,
    }
    total = sum(costs.values())

    return BudgetResponse(
        **costs,
        total_cost=total,
        per_person_cost=(total / req.travellers).quantize(Decimal("0.01")),
        assumptions=["Sample prices, not live quotes", "Round trip", "2 people per room", "Nights = days - 1"],
    )