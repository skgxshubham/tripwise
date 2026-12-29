from app.services.attractions import search_attractions

def test_less_crowded_nature():
    results = search_attractions("Manali", ["nature", "less_crowded"])
    assert [a.name for a in results] == ["Jogini Waterfall", "Van Vihar"]

def test_unknown_destination():
    assert search_attractions("Goa", []) == []