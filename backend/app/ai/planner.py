from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.schemas.trip import Itinerary, TripRequest
from app.tools.registry import TOOLS, dispatch

from app.schemas.budget import BudgetRequest
from app.schemas.trip import PlanResponse
from app.services.attractions import search_attractions
from app.services.budget import estimate_budget
from app.services.validator import validate_itinerary

load_dotenv(Path(__file__).resolve().parents[3] / ".env")

MODEL = "gemini-3.5-flash-lite"
MAX_ROUNDS = 5

def generate_itinerary(trip: TripRequest) -> PlanResponse:
    client = genai.Client(http_options={"timeout": 60_000})
    declarations = [
        types.FunctionDeclaration(name=name, description=text,
                                  parameters_json_schema=schema.model_json_schema())
        for name, (schema, _, text) in TOOLS.items()
    ]
    config = types.GenerateContentConfig(tools=[types.Tool(function_declarations=declarations)])

    days = (trip.end_date - trip.start_date).days + 1
    prompt = f"""Plan a {days}-day trip: {trip.model_dump_json()}
First use the tools to get attractions, the route and the budget.
Use the route duration to keep travel days light."""
    history = [types.Content(role="user", parts=[types.Part(text=prompt)])]
    allowed = set()

    for _ in range(MAX_ROUNDS):
        response = client.models.generate_content(model=MODEL, contents=history, config=config)
        history.append(response.candidates[0].content)
        if not response.function_calls:
            break

        parts = []
        for call in response.function_calls:
            result = dispatch(call.name, call.args or {})
            print(f"Tool: {call.name} {call.args}")
            allowed.update(a["id"] for a in result.get("attractions", []))
            parts.append(types.Part(function_response=types.FunctionResponse(
                id=call.id, name=call.name, response=result)))
        history.append(types.Content(role="user", parts=parts))
    else:
        raise ValueError("Tool round limit reached")

    if not allowed:
        raise LookupError("No matching attractions")

        attractions = {a.id: a for a in search_attractions(trip.destination, []) if a.id in allowed}
    request = "Return the itinerary using only attraction ids from the tool results."

    for attempt in range(3):  # first plan + 2 revisions
        history.append(types.Content(role="user", parts=[types.Part(text=request)]))
        final = client.models.generate_content(
            model=MODEL, contents=history,
            config={"response_mime_type": "application/json", "response_schema": Itinerary})
        history.append(final.candidates[0].content)
        plan = Itinerary.model_validate_json(final.text)
        issues = validate_itinerary(plan, trip, attractions)
        if not issues:
            break
        print(f"Validation issues: {issues}")
        request = f"Fix these problems and return the full itinerary: {issues}"

    if any(a.attraction_id not in attractions for d in plan.days for a in d.activities):
        raise ValueError("Plan still contains unknown attractions")

    budget = estimate_budget(BudgetRequest(
        origin=trip.origin, destination=trip.destination, travellers=trip.travellers,
        days=days, transport_mode=trip.transport_mode,
        accommodation_type=trip.accommodation_type))
    if budget.per_person_cost > trip.budget_per_person:
        issues.append(f"Over budget: about ₹{budget.per_person_cost} per person")

    return PlanResponse(days=plan.days, warnings=issues, budget=budget)
    return plan