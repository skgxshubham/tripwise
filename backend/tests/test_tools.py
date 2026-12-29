from app.tools.registry import dispatch

def test_unknown_tool():
    assert "error" in dispatch("delete_everything", {})

def test_bad_arguments():
    assert "error" in dispatch("estimate_route", {"origin": "Delhi"})