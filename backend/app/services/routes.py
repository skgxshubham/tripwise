from app.services.attractions import load

def estimate_route(origin: str, destination: str, transport_mode: str) -> dict:
    key = f"{origin}-{destination}".lower()
    try:
        return load("routes.json")[key][transport_mode]
    except KeyError:
        raise ValueError("No route data for this trip")