import pytest
from app.services.routes import estimate_route

def test_known_route():
    assert estimate_route("Delhi", "Manali", "bus")["source"] == "sample"

def test_unknown_route():
    with pytest.raises(ValueError):
        estimate_route("Delhi", "Goa", "bus")