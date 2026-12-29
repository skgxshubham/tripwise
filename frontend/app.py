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