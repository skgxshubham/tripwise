from pydantic import BaseModel

from app.schemas.budget import BudgetRequest
from app.services.attractions import search_attractions
from app.services.budget import estimate_budget
from app.services.routes import estimate_route

class SearchArgs(BaseModel):
    destination: str
    interests: list[str] = []

class RouteArgs(BaseModel):
    origin: str
    destination: str
    transport_mode: str

def run_search(args):
    found = search_attractions(args.destination, args.interests)
    return {"attractions": [a.model_dump(mode="json") for a in found]}

def run_route(args):
    return estimate_route(args.origin, args.destination, args.transport_mode)

def run_budget(args):
    return estimate_budget(args).model_dump(mode="json")

TOOLS = {
    "search_attractions": (SearchArgs, run_search, "Find attractions. Interests may include less_crowded."),
    "estimate_route": (RouteArgs, run_route, "Get travel distance and duration."),
    "estimate_trip_budget": (BudgetRequest, run_budget, "Calculate the trip cost in INR."),
}

def dispatch(name: str, args: dict) -> dict:
    if name not in TOOLS:
        return {"error": "Unknown tool"}
    schema, function, _ = TOOLS[name]
    try:
        return function(schema(**args))
    except ValueError as error:
        return {"error": str(error)}