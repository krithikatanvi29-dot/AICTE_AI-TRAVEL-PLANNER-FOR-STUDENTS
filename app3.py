# IMPORTS
from dotenv import load_dotenv
load_dotenv()

import streamlit as st
import os
import google.generativeai as genai
import pandas as pd
from datetime import datetime

# CONFIGURE GEMINI API

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    st.error("API key not found. Please set GOOGLE_API_KEY in your environment variables.") 
genai.configure(api_key=api_key)

# PAGE CONFIG

st.set_page_config(page_title="AI Travel Planner", layout="wide")
st.header("🎒 AI Travel Planner for Students")
st.warning(
    "⚠️ This tool provides estimated travel suggestions and budget approximations. "
    "Prices may vary. Please verify before booking."
)

# INITIALIZE SESSION STATE
if "travel_plan" not in st.session_state:
    st.session_state.travel_plan = ""

if "budget_data" not in st.session_state:
    st.session_state.budget_data = {}

if "history" not in st.session_state:
    st.session_state.history = []

# GEMINI RESPONSE FUNCTION

def generate_travel_plan(prompt):
    model = genai.GenerativeModel("gemini-2.5-flash")

    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error generating plan: {str(e)}"


#  SIDEBAR – STUDENT CONTEXT
with st.sidebar:
    st.subheader("🧳 Trip Details")

    starting_city = st.text_input("Starting City")
    destination = st.text_input("Destination")

    days = st.slider("Number of Days", 1, 10, 3)

    budget = st.selectbox(
        "Budget Range (Per Person)",
        ["Low (₹3000–6000)", "Medium (₹6000–12000)", "High (₹12000+)"]
    )

    travel_mode = st.selectbox(
        "Preferred Travel Mode",
        ["Bus", "Train", "Flight", "Flexible"]
    )

    stay_type = st.selectbox(
        "Accommodation Type",
        ["Hostel", "Budget Hotel", "Comfort Hotel"]
    )

    food_pref = st.selectbox(
        "Food Preference",
        ["Vegetarian", "Non-Vegetarian", "Vegan", "No Preference"]
    )

    interests = st.multiselect(
        "Interests",
        ["Nature", "Adventure", "Historical", "Shopping", "Food Exploration"]
    )

# 📂 MAIN TABS
tab1, tab2, tab3 = st.tabs(
    ["🗺 Plan Trip", "💰 Budget Breakdown", "📁 Export & History"]
)

# TAB 1 – GENERATE ITINERARY

with tab1:
    st.subheader("Generate Personalized Itinerary")

    if st.button("Create Travel Plan"):

        if not destination or not starting_city:
            st.warning("Please enter starting city and destination.")
        else:
            with st.spinner("Designing your personalized travel plan..."):

                prompt = f"""
You are an expert student travel planner.

Create a {days}-day travel itinerary from {starting_city} to {destination}.

Constraints:
- Budget: {budget}
- Travel Mode: {travel_mode}
- Stay Type: {stay_type}
- Food Preference: {food_pref}
- Interests: {interests}

Requirements:
1. Day-wise detailed itinerary
2. Suggested transport options
3. Affordable food recommendations
4. Hidden gems (if possible)
5. Safety tips for students
6. Estimated total budget breakdown
7. Cost per person

Ensure it is practical and student-friendly.
"""

                response = generate_travel_plan(prompt)

                st.session_state.travel_plan = response
                st.session_state.history.append({
                    "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "destination": destination,
                    "plan": response
                })

                st.subheader("🗺 Your Travel Plan")
                st.markdown(response)

# TAB 2 – BUDGET BREAKDOWN
with tab2:
    st.subheader("Estimated Budget Calculator")

    travel_cost = st.number_input("Travel Cost (₹)", min_value=0)
    stay_cost = st.number_input("Stay Cost (₹)", min_value=0)
    food_cost = st.number_input("Food Cost (₹)", min_value=0)
    local_transport = st.number_input("Local Transport (₹)", min_value=0)
    entry_fees = st.number_input("Entry Fees / Activities (₹)", min_value=0)

    if st.button("Calculate Total Budget"):

        total = travel_cost + stay_cost + food_cost + local_transport + entry_fees

        budget_data = {
            "Category": ["Travel", "Stay", "Food", "Local Transport", "Entry Fees"],
            "Cost (₹)": [
                travel_cost,
                stay_cost,
                food_cost,
                local_transport,
                entry_fees,
            ],
        }

        df = pd.DataFrame(budget_data)

        st.session_state.budget_data = df

        st.dataframe(df)
        st.success(f"💰 Total Estimated Cost: ₹{total}")

# 📁 TAB 3 – EXPORT & HISTORY
with tab3:
    st.subheader("Download Travel Plan")

    if st.session_state.travel_plan:
        st.download_button(
            label="Download Travel Plan",
            data=st.session_state.travel_plan,
            file_name="travel_plan.txt",
            mime="text/plain"
        )
    else:
        st.info("No travel plan generated yet.")

    st.subheader("📜 Previous Plans")

    if st.session_state.history:
        for item in reversed(st.session_state.history):
            st.markdown(f"**🕒 {item['date']} – {item['destination']}**")
            st.markdown("---")
    else:
        st.info("No history available.")