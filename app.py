import math
import streamlit as st

st.set_page_config(page_title="Duct Static Pressure Calculator", layout="centered")

st.title("💨 HVAC Duct Static Pressure Calculator")
st.write("Calculate air velocity, hydraulic diameter, and friction loss for duct runs.")

st.header("1. Input Parameters")

col1, col2 = st.columns(2)

with col1:
    cfm = st.number_input("Airflow (CFM)", min_value=1.0, value=1000.0, step=50.0)
    duct_type = st.selectbox("Duct Shape", ["Round", "Rectangular"])
    width = st.number_input("Duct Width or Round Dia. (in)", min_value=1.0, value=18.0, step=1.0)
    
    if duct_type == "Rectangular":
        height = st.number_input("Duct Height (in)", min_value=1.0, value=12.0, step=1.0)
    else:
        height = 0.0

with col2:
    length = st.number_input("Straight Duct Length (ft)", min_value=0.0, value=50.0, step=5.0)
    eqv_len = st.number_input("Fitting Equivalent Length (ft)", min_value=0.0, value=25.0, step=5.0)
    
    roughness_dict = {
        "Galvanized Steel (0.00025 ft)": 0.00025,
        "PVC / Smooth Plastic (0.0001 ft)": 0.0001,
        "Flexible Duct (0.003 ft)": 0.003
    }
    selected_mat = st.selectbox("Duct Material", list(roughness_dict.keys()))
    roughness = roughness_dict[selected_mat]

# Calculations
if duct_type == "Round":
    d_hyd = width
    area_sqft = math.pi * ((d_hyd / 2) ** 2) / 144.0
else:
    d_hyd = 1.30 * ((width * height) ** 0.625) / ((width + height) ** 0.25)
    area_sqft = (width * height) / 144.0

velocity = cfm / area_sqft
d_ft = d_hyd / 12.0
reynolds = (velocity / 60.0) * d_ft / 1.63e-4 if velocity > 0 else 0

if reynolds > 0:
    f = 0.25 / (math.log10((roughness / (3.7 * d_ft)) + (5.74 / (reynolds ** 0.9)))) ** 2
    dh_100 = f * (100.0 / d_ft) * ((velocity / 4005.0) ** 2)
else:
    dh_100 = 0.0

total_length = length + eqv_len
total_loss = dh_100 * (total_length / 100.0)

st.divider()
st.header("2. Calculation Results")

res_col1, res_col2 = st.columns(2)

with res_col1:
    st.metric("Air Velocity", f"{velocity:,.0f} FPM")
    st.metric("Hydraulic Diameter", f"{d_hyd:.2f} in")
    st.metric("Friction Loss Rate (Δh / 100')", f"{dh_100:.4f} in. w.g.")

with res_col2:
    st.metric("Total Equivalent Length", f"{total_length:,.1f} ft")
    st.metric("Total Static Pressure Drop (Δh)", f"{total_loss:.4f} in. w.g.")
