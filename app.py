import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="ADCS Optimization", layout="wide")

st.title("🚀 CubeSat ADCS Optimization Dashboard")
st.write("Mixed-Integer Nonlinear Programming Methodology")

# Sidebar
with st.sidebar:
    st.header("Configuration")
    n_orbits = st.slider("Number of Orbits", 1, 50, 10)
    soc_min = st.slider("Minimum SOC (%)", 50, 90, 76)
    
    if st.button("Run Optimization"):
        st.session_state.run = True

# Generate sample data
if 'run' in st.session_state and st.session_state.run:
    # Configurations
    configs = ['C1 (-Z, Y-face)', 'C2 (-Z, Z-face)', 'C3 (-X, Y-face)', 'C4 (-X, Z-face)']
    
    # Metrics
    metrics = pd.DataFrame({
        'Configuration': configs,
        'Energy (W-hr)': [320.5, 415.2, 580.1, 490.3],
        'Imaging Events': [22, 18, 15, 20],
        'SOC Margin (%)': [24, 18, 5, 15],
        'Feasibility': ['✅', '✅', '❌', '✅']
    })
    
    # Display results
    st.header("Optimization Results")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Best Energy", "320.5 W-hr", "C1")
    with col2:
        st.metric("Max Events", "22", "C1")
    with col3:
        st.metric("Feasible", "3/4", "75%")
    
    st.dataframe(metrics, use_container_width=True)
    
    # Constraint Summary
    st.header("Constraint Satisfaction")
    
    constraints = pd.DataFrame({
        'Constraint': ['SOC ≥ 76%', 'Activity Exclusivity', 'Power Limits', 'Slew Rate'],
        'Status': ['✅ Satisfied', '✅ Satisfied', '✅ Satisfied', '⚠️ Warning'],
        'Margin': ['24%', '100%', '35%', '5%']
    })
    
    st.dataframe(constraints, use_container_width=True)
    
    # Methodology Steps
    st.header("Methodology Steps")
    
    steps = [
        "1. Problem Formulation: MINLP with geometric variables",
        "2. Configuration Enumeration: 4 combinations",
        "3. Reduced MINLP: Branch-and-bound optimization",
        "4. Constraint Verification: SOC ≥ 76%, power limits",
        "5. Pareto Analysis: Energy vs Imaging trade-off",
        "6. Solution Selection: Weight calibration"
    ]
    
    for step in steps:
        st.write(step)
else:
    st.info("Configure parameters in the sidebar and click 'Run Optimization' to start.")
