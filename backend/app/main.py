from fastapi import FastAPI
from fastapi import HTTPException
from app.schemas.budget import BudgetRequest, BudgetResponse
from app.services.budget import estimate_budget
from fastapi import Query
from app.services.attractions import load, search_attractions
from app.services.routes import estimate_route
from app.ai.planner import generate_itinerary
from app.schemas.trip import Itinerary, TripRequest

app = FastAPI(title="TripWise API", version="1.0.0")

@app.get("/api/v1/health")
def health_check():
    return {"status": "healthy", "application": "TripWise", "version": "1.0.0"}

@app.post("/api/v1/trips/estimate-budget", response_model=BudgetResponse)
def budget_endpoint(request: BudgetRequest):
    try:
        return estimate_budget(request)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))
    
@app.get("/api/v1/destinations")
def destinations():
    return load("destinations.json")

@app.get("/api/v1/attractions")
def attractions(destination: str, interests: list[str] = Query(default=[])):
    return search_attractions(destination, interests)

@app.get("/api/v1/route")
def route(origin: str, destination: str, transport_mode: str):
    try:
        return estimate_route(origin, destination, transport_mode)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))

@app.post("/api/v1/trips/plan", response_model=Itinerary)
def plan_trip(trip: TripRequest):
    try:
        return generate_itinerary(trip)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except Exception as error:
        print(f"Planning failed: {error}")
        raise HTTPException(status_code=502, detail="Could not generate a plan")