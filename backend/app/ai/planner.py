from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.schemas.trip import Itinerary, TripRequest
from app.tools.registry import TOOLS, dispatch

load_dotenv(Path(__file__).resolve().parents[3] / ".env")

MODEL = "gemini-3.5-flash-lite"
MAX_ROUNDS = 5

def generate_itinerary(trip: TripRequest) -> Itinerary:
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

    history.append(types.Content(role="user", parts=[types.Part(
        text="Now return the itinerary using only attraction ids from the tool results, each at most once.")]))
    final = client.models.generate_content(
        model=MODEL, contents=history,
        config={"response_mime_type": "application/json", "response_schema": Itinerary})
    plan = Itinerary.model_validate_json(final.text)

    used = [a.attraction_id for d in plan.days for a in d.activities]
    if set(used) - allowed or len(used) != len(set(used)):
        raise ValueError("Gemini returned unknown or repeated attractions")
    return plan