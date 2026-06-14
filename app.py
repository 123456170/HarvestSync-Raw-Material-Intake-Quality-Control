import streamlit as st
import pandas as pd

st.set_page_config(page_title="HarvestSync", layout="wide")

st.title("🌾 HarvestSync – Raw Material Intake & Quality Control")

st.markdown("""
AI-assisted system for grading harvest batches, blending optimization,
process tuning, and yield prediction.
""")

# -----------------------------
# INPUT SECTION
# -----------------------------
st.header("📥 Batch Intake Data")

col1, col2, col3 = st.columns(3)

with col1:
    crop_type = st.text_input("Crop Type", "Wheat")
    field_id = st.text_input("Field ID", "F-101")
    harvest_date = st.date_input("Harvest Date")

with col2:
    moisture = st.number_input("Moisture (%)", 0.0, 100.0, 12.0)
    brix = st.number_input("Brix / Sugar (%)", 0.0, 50.0, 10.0)
    protein = st.number_input("Protein (%)", 0.0, 50.0, 10.0)

with col3:
    foreign_matter = st.number_input("Foreign Matter (%)", 0.0, 20.0, 1.0)
    weight = st.number_input("Batch Weight (tonnes)", 0.0, 10000.0, 100.0)

# -----------------------------
# GRADING FUNCTION
# -----------------------------
def grade_batch(moisture, brix, protein, foreign_matter):
    if foreign_matter > 3:
        return "REJECT"
    if moisture < 12 and brix > 12 and protein > 11:
        return "PREMIUM"
    elif moisture < 15 and brix > 8:
        return "STANDARD"
    else:
        return "MARGINAL"

grade = grade_batch(moisture, brix, protein, foreign_matter)

# -----------------------------
# PROCESS MODEL (simplified)
# -----------------------------
def process_params(moisture, brix, protein):
    dryer_temp = 120 - (moisture * 0.8)
    pressure = 50 + (protein * 2)
    concentration_time = 30 + (brix * 1.5)
    additive = max(0, 10 - protein)

    return dryer_temp, pressure, concentration_time, additive

dryer_temp, pressure, conc_time, additive = process_params(moisture, brix, protein)

# -----------------------------
# YIELD MODEL (simple heuristic)
# -----------------------------
def yield_prediction(moisture, foreign_matter):
    base = 85
    loss = (moisture * 0.5) + (foreign_matter * 2)
    return max(40, base - loss)

yield_pct = yield_prediction(moisture, foreign_matter)

# -----------------------------
# BLENDING SIMULATION
# -----------------------------
def blending_suggestion(grade):
    if grade == "PREMIUM":
        return "No blending required"
    elif grade == "STANDARD":
        return "Blend 70% current + 30% premium stock"
    elif grade == "MARGINAL":
        return "Blend 50% current + 50% premium stock OR reject"
    else:
        return "Reject batch"

blend_plan = blending_suggestion(grade)

# -----------------------------
# OUTPUT
# -----------------------------
st.header("📊 Quality Assessment")

st.metric("Batch Grade", grade)
st.metric("Estimated Yield (%)", round(yield_pct, 2))

st.subheader("⚙️ Process Setpoints")
st.write(f"Dryer Inlet Temperature: **{dryer_temp:.2f} °C**")
st.write(f"Extraction Pressure: **{pressure:.2f} bar**")
st.write(f"Concentration Time: **{conc_time:.2f} min**")
st.write(f"Additive Dosing: **{additive:.2f} units**")

st.subheader("🔗 Blending Recommendation")
st.info(blend_plan)

# -----------------------------
# COST MODEL (simple placeholder)
# -----------------------------
cost_per_ton = 200  # assumed raw cost
finished_yield_ton = weight * (yield_pct / 100)
cost_per_unit = (weight * cost_per_ton) / max(finished_yield_ton, 1)

st.subheader("💰 Cost Analysis")
st.write(f"Raw Material Cost per Ton of Input: ${cost_per_ton}")
st.write(f"Estimated Finished Product (tonnes): {finished_yield_ton:.2f}")
st.write(f"Cost per Ton of Finished Product: ${cost_per_unit:.2f}")

# -----------------------------
# TRACEABILITY CERTIFICATE
# -----------------------------
st.header("📜 Raw Material Intake Certificate")

certificate = {
    "Crop": crop_type,
    "Field ID": field_id,
    "Harvest Date": str(harvest_date),
    "Moisture %": moisture,
    "Brix": brix,
    "Protein %": protein,
    "Foreign Matter %": foreign_matter,
    "Weight (tonnes)": weight,
    "Grade": grade,
    "Yield %": yield_pct,
    "Blend Plan": blend_plan
}

st.json(certificate)

# -----------------------------
# WARNING FLAG
# -----------------------------
if foreign_matter > 3:
    st.error("⚠ Foreign matter exceeds 3% — Manual cleaning required before intake.")