from fastapi import FastAPI
from fastapi import HTTPException
from app.schemas.budget import BudgetRequest, BudgetResponse
from app.services.budget import estimate_budget
from fastapi import Query
from app.services.attractions import load, search_attractions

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