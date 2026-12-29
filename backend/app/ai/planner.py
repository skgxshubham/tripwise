import json
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from app.schemas.trip import Itinerary, TripRequest
from app.services.attractions import search_attractions

load_dotenv(Path(__file__).resolve().parents[3] / ".env")

def generate_itinerary(trip: TripRequest) -> Itinerary:
    places = search_attractions(trip.destination, trip.interests)
    if not places:
        raise LookupError("No matching attractions")

    days = (trip.end_date - trip.start_date).days + 1
    data = json.dumps([p.model_dump(mode="json") for p in places])
    prompt = f"""Plan a {days}-day {trip.travel_pace} trip to {trip.destination}.
Use only attraction ids from this list, each at most once: {data}
Day 1 is arrival, so add one short activity. Plan one short activity on the last day too.
Plan 2 activities on other days where enough attractions remain."""

    client = genai.Client()
    model_name = "gemini-3.5-flash-lite"
    print(f"Using model: {model_name!r}")
    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config={"response_mime_type": "application/json", "response_schema": Itinerary},
    )
    plan = Itinerary.model_validate_json(response.text)

    used = [a.attraction_id for d in plan.days for a in d.activities]
    if set(used) - {p.id for p in places} or len(used) != len(set(used)):
        raise ValueError("Gemini returned unknown or repeated attractions")
    return plan