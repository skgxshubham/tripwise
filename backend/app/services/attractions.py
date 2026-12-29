import json
from pathlib import Path

from app.schemas.attraction import Attraction

DATA_DIR = Path(__file__).resolve().parents[3] / "data"

def load(filename):
    return json.loads((DATA_DIR / filename).read_text(encoding="utf-8"))

def search_attractions(destination: str, interests: list[str]) -> list[Attraction]:
    items = [Attraction(**a) for a in load("attractions.json")
             if a["destination"].lower() == destination.lower()]
    if "less_crowded" in interests:
        items = [a for a in items if a.crowd_level != "high"]

    wanted = set(interests) - {"less_crowded"}
    if wanted:
        items = [a for a in items if wanted & set(a.tags)]
        items.sort(key=lambda a: len(wanted & set(a.tags)), reverse=True)
    return items