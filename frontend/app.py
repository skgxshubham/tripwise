import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000/api/v1"

st.title("TripWise")

if st.button("Check backend"):
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        response.raise_for_status()
        st.success(f"Backend is {response.json()['status']}")
    except requests.RequestException as error:
        st.error(f"Could not reach the backend: {error}")