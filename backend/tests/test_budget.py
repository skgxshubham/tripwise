from app.schemas.budget import BudgetRequest
from app.services.budget import estimate_budget

def test_delhi_manali():
    result = estimate_budget(BudgetRequest(
        origin="Delhi", destination="Manali", travellers=3, days=4,
        transport_mode="bus", accommodation_type="budget"))
    assert result.total_cost == 32400
    assert result.per_person_cost == 10800