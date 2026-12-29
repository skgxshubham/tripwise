from datetime import date, timedelta
from decimal import Decimal

import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000/api/v1"

st.title("TripWise")

with st.form("budget_form"):
    origin = st.text_input("Origin", "Delhi")
    destination = st.text_input("Destination", "Manali")
    start_date = st.date_input("Start date", date.today() + timedelta(days=17))
    end_date = st.date_input("End date", date.today() + timedelta(days=20))
    travellers = st.number_input("Travellers", min_value=1, value=3)
    budget = st.number_input("Budget per person (INR)", min_value=1, value=15000)
    mode = st.selectbox("Transport", ["bus"])
    stay = st.selectbox("Accommodation", ["budget"])
    submitted = st.form_submit_button("Estimate budget")
    plan_clicked = st.form_submit_button("Generate plan")
    interests = st.multiselect("Interests", ["nature", "photography", "culture", "food", "adventure", "less_crowded"])

if submitted:
    if end_date < start_date:
        st.error("End date must be on or after the start date.")
        st.stop()

    payload = {
        "origin": origin.strip(),
        "destination": destination.strip(),
        "travellers": travellers,
        "days": (end_date - start_date).days + 1,
        "transport_mode": mode,
        "accommodation_type": stay,
    }
    try:
        response = requests.post(f"{API_URL}/trips/estimate-budget", json=payload, timeout=10)
        if response.status_code == 404:
            st.warning(response.json()["detail"])
            st.stop()
        response.raise_for_status()
    except requests.RequestException as error:
        st.error(f"Request failed: {error}")
        st.stop()

    data = response.json()
    per_person = Decimal(data["per_person_cost"])

    st.metric("Total for the group", f"₹{Decimal(data['total_cost']):,.0f}")
    st.metric("Per person", f"₹{per_person:,.0f}")

    difference = budget - per_person
    if difference >= 0:
        st.success(f"Within budget, with ₹{difference:,.0f} to spare per person")
    else:
        st.error(f"Over budget by ₹{-difference:,.0f} per person")

    for item in ["transport", "accommodation", "food", "local_transport", "activity"]:
        st.write(f"{item.replace('_', ' ').title()}: ₹{Decimal(data[item + '_cost']):,.0f}")

    st.caption("Assumptions: " + "; ".join(data["assumptions"]))

    try:
        route = requests.get(f"{API_URL}/route", params={
            "origin": origin.strip(), "destination": destination.strip(),
            "transport_mode": mode}, timeout=10)
        places = requests.get(f"{API_URL}/attractions", params={
            "destination": destination.strip(), "interests": interests}, timeout=10)
        places.raise_for_status()
    except requests.RequestException as error:
        st.error(f"Request failed: {error}")
        st.stop()

    if route.ok:
        r = route.json()
        st.subheader("Route")
        st.write(f"About {r['distance_km']} km, {r['duration_hours']} hours ({r['source']} data)")

    st.subheader("Attractions")
    if not places.json():
        st.info("No matching attractions in the dataset.")
    for p in places.json():
        st.write(f"**{p['name']}**: {p['duration_hours']} h, ₹{p['estimated_cost']}, crowd: {p['crowd_level']} (indicative)")

if plan_clicked:
    payload = {
        "origin": origin.strip(), "destination": destination.strip(),
        "start_date": start_date.isoformat(), "end_date": end_date.isoformat(),
        "travellers": travellers, "budget_per_person": budget,
        "transport_mode": mode, "accommodation_type": stay,
        "interests": interests,
    }
    try:
        with st.spinner("Planning your trip..."):
            plan = requests.post(f"{API_URL}/trips/plan", json=payload, timeout=90)
            plan.raise_for_status()
            places = requests.get(f"{API_URL}/attractions",
                                  params={"destination": destination.strip()}, timeout=10)
            places.raise_for_status()
    except requests.RequestException as error:
        st.error(f"Could not generate the plan: {error}")
        st.stop()

    info = {p["id"]: p for p in places.json()}
    for day in plan.json()["days"]:
        st.subheader(f"Day {day['day']}: {day['title']}")
        if not day["activities"]:
            st.write("Free time or travel")
        for activity in day["activities"]:
            p = info[activity["attraction_id"]]
            st.write(f"**{p['name']}** ({p['duration_hours']} h, about ₹{p['estimated_cost']})")
            st.write(activity["note"])
            result = plan.json()
            st.write(f"Estimated cost per person: ₹{result['budget']['per_person_cost']}")
            for warning in result["warnings"]:
                st.warning(warning)
    st.caption("Notes are AI-written and not verified.")