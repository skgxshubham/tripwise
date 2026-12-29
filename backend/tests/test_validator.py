from app.schemas.trip import Itinerary, TripRequest
from app.services.attractions import search_attractions
from app.services.validator import validate_itinerary

def test_busy_arrival_day():
    trip = TripRequest(origin="Delhi", destination="Manali", start_date="2027-01-15",
                       end_date="2027-01-15", travellers=1, budget_per_person=15000)
    plan = Itinerary(days=[{"day": 1, "title": "x",
                            "activities": [{"attraction_id": "m3", "note": "x"}]}])
    places = {a.id: a for a in search_attractions("Manali", [])}
    assert validate_itinerary(plan, trip, places)