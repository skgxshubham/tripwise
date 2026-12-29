DAY_LIMITS = {"relaxed": 5, "moderate": 7, "packed": 9}

def validate_itinerary(plan, trip, attractions: dict) -> list[str]:
    issues = []
    days = (trip.end_date - trip.start_date).days + 1
    if [d.day for d in plan.days] != list(range(1, days + 1)):
        issues.append(f"The plan must have days 1 to {days} in order")

    used = [a.attraction_id for d in plan.days for a in d.activities]
    if len(used) != len(set(used)):
        issues.append("An attraction is repeated")

    for day in plan.days:
        if any(a.attraction_id not in attractions for a in day.activities):
            issues.append(f"Day {day.day} uses an unknown attraction")
            continue
        hours = sum(attractions[a.attraction_id].duration_hours for a in day.activities)
        limit = DAY_LIMITS.get(trip.travel_pace, 5)
        if day.day in (1, days):
            limit = 2  # travel days
        if hours > limit:
            issues.append(f"Day {day.day} has {hours} hours; the limit is {limit}")
    return issues