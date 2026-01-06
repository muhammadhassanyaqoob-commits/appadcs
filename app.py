import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from datetime import datetime
from io import StringIO

# Page configuration
st.set_page_config(
    page_title="CubeSat ADCS Optimization Dashboard",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E3A8A;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.8rem;
        color: #2563EB;
        border-bottom: 2px solid #60A5FA;
        padding-bottom: 0.5rem;
        margin-top: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #60A5FA 0%, #3B82F6 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .stButton>button {
        background: linear-gradient(45deg, #3B82F6, #8B5CF6);
        color: white;
        border: none;
        padding: 0.5rem 2rem;
        border-radius: 5px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<h1 class="main-header">🚀 CubeSat ADCS Optimization Methodology Dashboard</h1>', unsafe_allow_html=True)

# Initialize session state
if 'optimization_run' not in st.session_state:
    st.session_state.optimization_run = False
if 'selected_pareto_point' not in st.session_state:
    st.session_state.selected_pareto_point = 3

# Sidebar
with st.sidebar:
    st.title("Configuration")
    
    st.markdown("### Optimization Parameters")
    
    # Problem setup
    n_orbits = st.slider("Number of Orbits", 1, 50, 10)
    events_per_orbit = st.slider("Max Events per Orbit", 1, 20, 5)
    
    st.markdown("### Objectives Weighting")
    energy_weight = st.slider("Energy Consumption Weight (w₁)", 0.0, 2.0, 1.0, 0.1)
    imaging_weight = st.slider("Imaging Events Weight (w₂)", 0.0, 2.0, 1.0, 0.1)
    
    st.markdown("### Safety Margins")
    soc_min = st.slider("Minimum SOC (%)", 50, 90, 76)
    slew_rate_max = st.slider("Max Slew Rate (deg/s)", 0.1, 5.0, 2.0, 0.1)
    
    st.markdown("### Configuration Selection")
    payload_direction = st.selectbox("Payload Facing", ["-Z", "-X"])
    panel_attachment = st.selectbox("Panel Attachment", ["Y-face", "Z-face"])
    panel_angle = st.slider("Panel Cant Angle (deg)", 0, 45, 15)
    
    if st.button("🚀 Run Optimization", use_container_width=True):
        st.session_state.optimization_run = True
        st.success("Optimization started!")

# Generate synthetic data
def generate_pareto_data():
    np.random.seed(42)
    n_points = 50
    energy_base = np.linspace(200, 800, n_points)
    imaging_events = 30 - 0.02 * energy_base + np.random.normal(0, 2, n_points)
    imaging_events = np.clip(imaging_events, 5, 25)
    
    configs = ['C1 (-Z, Y-face)', 'C2 (-Z, Z-face)', 'C3 (-X, Y-face)', 'C4 (-X, Z-face)']
    config_colors = ['#3B82F6', '#10B981', '#8B5CF6', '#EF4444']
    
    data = []
    for i, config in enumerate(configs):
        offset = i * 0.5
        config_energy = energy_base + np.random.normal(0, 20, n_points)
        config_events = imaging_events + np.random.normal(offset, 1, n_points)
        
        for e, ev in zip(config_energy, config_events):
            data.append({
                'Configuration': config,
                'Energy': e,
                'Events': ev,
                'Color': config_colors[i]
            })
    
    return pd.DataFrame(data)

def generate_constraint_data():
    categories = ['Configuration', 'Scheduling', 'Safety', 'Dynamics', 'Power', 'Temporal', 'Geometric', 'Recovery', 'Bounds']
    margins = np.array([100, 95, 85, 90, 88, 92, 87, 93, 98])  # Example margins
    return categories, margins

# Main content area
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Overview", 
    "🔧 Methodology", 
    "📈 Pareto Analysis", 
    "⚙️ Constraints",
    "📅 Schedule",
    "📊 Results"
])

with tab1:
    st.markdown('<h2 class="section-header">System Overview</h2>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h3>Problem Type</h3>
            <p style="font-size: 1.5rem;">Multi-Objective MINLP</p>
            <p>Mixed-Integer Nonlinear Programming</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h3>Decision Variables</h3>
            <p style="font-size: 1.5rem;">4 Binary + 2 Continuous</p>
            <p>Configuration & Schedule</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <h3>Constraints</h3>
            <p style="font-size: 1.5rem;">9 Categories</p>
            <p>Safety, Power, Dynamics</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("### Methodology Flow")
    
    # Create flowchart image using Matplotlib
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis('off')
    
    # Define positions for flowchart elements
    nodes = [
        ("Start", 1, 7, "ellipse"),
        ("Initialize", 3, 7, "rectangle"),
        ("Config\nEnumeration", 5, 7, "diamond"),
        ("Reduced\nMINLP", 7, 7, "rectangle"),
        ("Constraints", 9, 7, "parallelogram"),
        ("Feasible?", 9, 5, "diamond"),
        ("Pareto\nAnalysis", 7, 3, "rectangle"),
        ("Solution", 5, 1, "ellipse"),
        ("Infeasible", 11, 5, "rectangle"),
    ]
    
    # Draw nodes
    colors = ['#4CAF50', '#2196F3', '#9C27B0', '#2196F3', '#FF9800', '#F44336', '#2196F3', '#4CAF50', '#FF5252']
    for i, (label, x, y, shape) in enumerate(nodes):
        if shape == "ellipse":
            ax.add_patch(patches.Ellipse((x, y), 1.5, 0.8, 
                                         facecolor=colors[i], edgecolor='black', lw=2))
        elif shape == "rectangle":
            ax.add_patch(patches.Rectangle((x-0.75, y-0.4), 1.5, 0.8,
                                          facecolor=colors[i], edgecolor='black', lw=2))
        elif shape == "diamond":
            ax.add_patch(patches.Polygon([(x, y+0.4), (x+0.75, y), (x, y-0.4), (x-0.75, y)],
                                        facecolor=colors[i], edgecolor='black', lw=2))
        elif shape == "parallelogram":
            ax.add_patch(patches.Polygon([(x-0.9, y+0.4), (x+0.6, y+0.4), (x+0.9, y-0.4), (x-0.6, y-0.4)],
                                        facecolor=colors[i], edgecolor='black', lw=2))
        
        ax.text(x, y, label, ha='center', va='center', fontsize=9, color='white', fontweight='bold')
    
    # Draw arrows
    arrows = [
        (1, 7, 3, 7),
        (3, 7, 5, 7),
        (5, 7, 7, 7),
        (7, 7, 9, 7),
        (9, 7, 9, 5),
        (9, 5, 7, 3),
        (7, 3, 5, 1),
        (9, 5, 11, 5),
    ]
    
    for x1, y1, x2, y2 in arrows:
        ax.arrow(x1, y1, x2-x1, y2-y1, head_width=0.1, head_length=0.1, 
                fc='black', ec='black', length_includes_head=True)
    
    plt.title("ADCS Optimization Flowchart", fontsize=14, fontweight='bold')
    st.pyplot(fig)
    
    # System components table
    st.markdown("### System Components")
    components = pd.DataFrame({
        'Component': ['Payload', 'Solar Array', 'Battery', 'Magnetorquer', 'Camera', 'Comm System'],
        'Status': ['Active', 'Active', 'Charging', 'Idle', 'Standby', 'Idle'],
        'Power (W)': [15.0, 12.5, 0.0, 0.0, 5.0, 8.0],
        'Temperature (°C)': [22.5, 25.0, 18.0, 20.0, 21.0, 23.0]
    })
    st.dataframe(components, use_container_width=True)

with tab2:
    st.markdown('<h2 class="section-header">Methodology Details</h2>', unsafe_allow_html=True)
    
    # Methodology steps
    steps = [
        {
            "step": 1,
            "title": "Problem Formulation",
            "description": "Define MINLP with geometric configuration and operational scheduling variables",
            "details": "Mixed-integer variables for configuration selection, continuous variables for angles, binary variables for activity scheduling"
        },
        {
            "step": 2,
            "title": "Configuration Enumeration",
            "description": "Systematically explore all geometric configurations (4 combinations)",
            "details": "Payload facing: [-Z, -X] × Panel attachment: [Y-face, Z-face]"
        },
        {
            "step": 3,
            "title": "Reduced MINLP Solution",
            "description": "Solve branch-and-bound with convex relaxations for each configuration",
            "details": "Fix configuration variables, optimize panel angle and schedule"
        },
        {
            "step": 4,
            "title": "Constraint Verification",
            "description": "Check hard constraints (SOC ≥ 76%, activity exclusivity, dynamics)",
            "details": "Immediate pruning of infeasible solutions"
        },
        {
            "step": 5,
            "title": "Pareto Front Generation",
            "description": "ε-constraint method for multi-objective optimization",
            "details": "Trade-off between energy consumption and imaging events"
        },
        {
            "step": 6,
            "title": "Robustness Analysis",
            "description": "Multi-scenario evaluation under uncertainty",
            "details": "Magnetic field, solar degradation, efficiency variations"
        },
        {
            "step": 7,
            "title": "Solution Selection",
            "description": "Weight calibration from Pareto front slopes",
            "details": "Select optimal configuration and schedule"
        }
    ]
    
    for step in steps:
        with st.expander(f"Step {step['step']}: {step['title']}"):
            st.write(f"**{step['description']}**")
            st.write(step['details'])
            
            # Add visualization for each step
            if step['step'] == 1:
                fig, ax = plt.subplots(figsize=(8, 4))
                categories = ['Continuous', 'Binary', 'Constraints']
                values = [2, 4, 9]
                colors = ['#3B82F6', '#8B5CF6', '#EF4444']
                
                bars = ax.bar(categories, values, color=colors)
                ax.set_ylabel('Count')
                ax.set_title('Problem Structure')
                
                # Add value labels
                for bar, value in zip(bars, values):
                    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                           str(value), ha='center', va='bottom')
                
                st.pyplot(fig)
            
            elif step['step'] == 2:
                config_table = pd.DataFrame({
                    'Payload Facing': ['-Z', '-Z', '-X', '-X'],
                    'Panel Attachment': ['Y-face', 'Z-face', 'Y-face', 'Z-face'],
                    'Combination ID': ['C1', 'C2', 'C3', 'C4']
                })
                st.table(config_table)
            
            elif step['step'] == 3:
                # Create convergence plot
                fig, ax = plt.subplots(figsize=(8, 4))
                x = np.linspace(0, 100, 50)
                y = 500 * np.exp(-x/30) + 50 * np.sin(x/5) + 100
                
                ax.plot(x, y, 'b-', linewidth=2, marker='o', markersize=4)
                ax.set_xlabel('Iterations')
                ax.set_ylabel('Energy Consumption (W-hr)')
                ax.set_title('Branch-and-Bound Convergence')
                ax.grid(True, alpha=0.3)
                
                st.pyplot(fig)
            
            elif step['step'] == 4:
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("SOC Safety Margin", "24%", "+4%")
                with col2:
                    st.metric("Constraint Violations", "0", "-")

with tab3:
    st.markdown('<h2 class="section-header">Pareto Analysis</h2>', unsafe_allow_html=True)
    
    # Generate Pareto data
    df_pareto = generate_pareto_data()
    
    # Create Pareto plot
    fig, ax = plt.subplots(figsize=(10, 6))
    
    configs = df_pareto['Configuration'].unique()
    colors = ['#3B82F6', '#10B981', '#8B5CF6', '#EF4444']
    
    for config, color in zip(configs, colors):
        df_config = df_pareto[df_pareto['Configuration'] == config]
        ax.scatter(df_config['Energy'], df_config['Events'], 
                  label=config, color=color, alpha=0.6, s=50)
    
    # Add Pareto front line
    pareto_energy = np.array([250, 350, 450, 550, 650, 750])
    pareto_events = np.array([24, 22, 19, 16, 13, 10])
    ax.plot(pareto_energy, pareto_events, 'r--', linewidth=2, label='Pareto Front')
    
    # Interactive point selection
    selected_idx = st.slider("Select Pareto Point", 0, len(pareto_energy)-1, 
                            st.session_state.selected_pareto_point)
    
    ax.scatter(pareto_energy[selected_idx], pareto_events[selected_idx], 
              color='gold', s=200, edgecolor='black', linewidth=2, 
              label='Selected Solution', zorder=5)
    
    ax.set_xlabel('Total Energy Consumption (W-hr)')
    ax.set_ylabel('Number of Imaging Events')
    ax.set_title('Pareto Front: Energy vs Imaging Events')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    st.pyplot(fig)
    
    # Show selected point details
    st.markdown(f"**Selected Solution:**")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Energy Consumption", f"{pareto_energy[selected_idx]:.1f} W-hr")
    with col2:
        st.metric("Imaging Events", f"{pareto_events[selected_idx]:.1f}")
    
    # Weight calibration
    st.markdown("### Weight Calibration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Calculate slopes and weight ratios
        slopes = -np.diff(pareto_events) / np.diff(pareto_energy)
        weight_ratios = -1 / slopes
        
        fig2, ax2 = plt.subplots(figsize=(6, 4))
        ax2.plot(pareto_energy[:-1], weight_ratios, 'b-o', linewidth=2)
        ax2.set_xlabel('Energy (W-hr)')
        ax2.set_ylabel('Weight Ratio w₁/w₂')
        ax2.set_title('Weight Ratio Along Pareto Front')
        ax2.grid(True, alpha=0.3)
        st.pyplot(fig2)
    
    with col2:
        # Current weight ratio
        current_ratio = energy_weight / imaging_weight if imaging_weight > 0 else float('inf')
        
        fig3, ax3 = plt.subplots(figsize=(6, 4))
        ax3.bar(['Current'], [current_ratio], color='#3B82F6')
        ax3.set_ylabel('Weight Ratio (w₁/w₂)')
        ax3.set_title(f'Current Weight Ratio: {current_ratio:.2f}')
        
        # Add reference lines
        ax3.axhline(y=1.0, color='green', linestyle='--', alpha=0.5, label='Balanced')
        ax3.axhline(y=2.5, color='red', linestyle='--', alpha=0.5, label='Energy Focused')
        
        ax3.legend()
        st.pyplot(fig3)

with tab4:
    st.markdown('<h2 class="section-header">Constraint Analysis</h2>', unsafe_allow_html=True)
    
    # Constraint data
    constraint_categories = {
        "Safety Constraints": {
            "SOC ≥ 76%": {"status": "✅ Satisfied", "margin": "24%", "criticality": "High"},
            "Activity Exclusivity": {"status": "✅ Satisfied", "margin": "100%", "criticality": "Medium"},
            "Slew Rate Limits": {"status": "✅ Satisfied", "margin": "40%", "criticality": "High"}
        },
        "Physical Constraints": {
            "Power Limits": {"status": "✅ Satisfied", "margin": "35%", "criticality": "High"},
            "Torque Limits": {"status": "✅ Satisfied", "margin": "50%", "criticality": "High"}
        },
        "Temporal Constraints": {
            "Eclipse Exclusion": {"status": "✅ Satisfied", "margin": "100%", "criticality": "Medium"},
            "Recovery Time": {"status": "✅ Satisfied", "margin": "30min", "criticality": "Medium"},
            "Time Budget": {"status": "✅ Satisfied", "margin": "45min", "criticality": "Low"}
        }
    }
    
    # Display constraints
    for category, constraints in constraint_categories.items():
        with st.expander(f"{category} ({len(constraints)} constraints)"):
            for constraint, details in constraints.items():
                col1, col2, col3 = st.columns([2, 1, 1])
                with col1:
                    st.write(f"**{constraint}**")
                with col2:
                    st.write(details["status"])
                with col3:
                    st.write(f"Margin: {details['margin']}")
    
    # Constraint margins visualization
    st.markdown("### Constraint Margins Visualization")
    
    categories, margins = generate_constraint_data()
    
    fig, ax = plt.subplots(figsize=(10, 6))
    y_pos = np.arange(len(categories))
    
    bars = ax.barh(y_pos, margins, color=plt.cm.viridis(margins/100))
    ax.set_yticks(y_pos)
    ax.set_yticklabels(categories)
    ax.set_xlabel('Margin (%)')
    ax.set_title('Constraint Margins (Higher is Better)')
    
    # Add value labels
    for bar, margin in zip(bars, margins):
        ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
               f'{margin}%', va='center')
    
    ax.axvline(x=100, color='green', linestyle='--', alpha=0.5, label='Perfect')
    ax.axvline(x=50, color='orange', linestyle='--', alpha=0.5, label='Minimum')
    
    ax.legend()
    st.pyplot(fig)
    
    # Constraint satisfaction timeline
    st.markdown("### Constraint Satisfaction Over Optimization")
    
    fig, ax = plt.subplots(figsize=(10, 4))
    iterations = np.arange(100)
    soc_margin = 20 + 10 * np.sin(iterations/10) + np.random.normal(0, 2, 100)
    soc_margin = np.maximum(soc_margin, 0)
    
    power_margin = 30 + 15 * np.sin(iterations/15 + 2) + np.random.normal(0, 3, 100)
    power_margin = np.maximum(power_margin, 0)
    
    ax.plot(iterations, soc_margin, 'g-', linewidth=2, label='SOC Margin')
    ax.plot(iterations, power_margin, 'b-', linewidth=2, label='Power Margin')
    
    ax.set_xlabel('Iteration')
    ax.set_ylabel('Margin (%)')
    ax.set_title('Constraint Margins Evolution')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    st.pyplot(fig)

with tab5:
    st.markdown('<h2 class="section-header">Operational Schedule</h2>', unsafe_allow_html=True)
    
    # Generate schedule data
    np.random.seed(42)
    n_orbits_schedule = min(n_orbits, 10)
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
    
    # Gantt chart
    activity_colors = {
        'imaging': '#3B82F6',
        'slew': '#EF4444',
        'recovery': '#10B981',
        'transmission': '#8B5CF6',
        'reception': '#F59E0B',
        'idle': '#6B7280'
    }
    
    y_pos = 0
    orbit_labels = []
    
    for orbit in range(n_orbits_schedule):
        time_offset = orbit * 90
        orbit_labels.append(f'Orbit {orbit+1}')
        
        # Eclipse period
        ax1.barh(y_pos, 15, left=time_offset + 60, height=0.6, 
                color='black', alpha=0.2, label='Eclipse' if orbit == 0 else "")
        
        # Activities
        activities = ['imaging', 'slew', 'recovery', 'transmission', 'idle']
        for i in range(min(events_per_orbit, 3)):  # Limit to 3 events for clarity
            activity = np.random.choice(activities, p=[0.3, 0.2, 0.2, 0.2, 0.1])
            start = time_offset + np.random.uniform(0, 60)
            duration = np.random.uniform(1, 15)
            
            ax1.barh(y_pos, duration, left=start, height=0.4,
                    color=activity_colors[activity], 
                    label=activity.capitalize() if orbit == 0 and i == 0 else "")
        
        y_pos += 1
    
    ax1.set_yticks(np.arange(n_orbits_schedule))
    ax1.set_yticklabels(orbit_labels)
    ax1.set_xlabel('Mission Time (minutes)')
    ax1.set_title('Operational Schedule Gantt Chart')
    ax1.legend(loc='upper right', bbox_to_anchor=(1.15, 1))
    ax1.grid(True, alpha=0.3)
    
    # SOC Profile
    mission_time = np.linspace(0, n_orbits_schedule * 90, 500)
    soc = 100 - 10 * np.sin(mission_time/20) - 5 * np.sin(mission_time/5) + np.random.normal(0, 1, 500)
    soc = np.clip(soc, soc_min, 100)
    
    ax2.plot(mission_time, soc, 'g-', linewidth=2, label='SOC')
    ax2.fill_between(mission_time, soc, soc_min, alpha=0.1, color='green')
    ax2.axhline(y=soc_min, color='red', linestyle='--', linewidth=2, label=f'Minimum ({soc_min}%)')
    
    ax2.set_xlabel('Mission Time (minutes)')
    ax2.set_ylabel('SOC (%)')
    ax2.set_title('Battery State of Charge Profile')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    ax2.set_ylim(soc_min - 5, 105)
    
    plt.tight_layout()
    st.pyplot(fig)
    
    # Schedule metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Orbits", n_orbits_schedule)
    with col2:
        st.metric("Events per Orbit", events_per_orbit)
    with col3:
        st.metric("SOC Minimum", f"{soc_min}%")
    with col4:
        st.metric("Total Mission Time", f"{n_orbits_schedule * 90} min")

with tab6:
    st.markdown('<h2 class="section-header">Optimization Results</h2>', unsafe_allow_html=True)
    
    if not st.session_state.optimization_run:
        st.warning("Please run the optimization from the sidebar to see results.")
    else:
        # Generate results
        np.random.seed(42)
        
        configs = ['C1 (-Z, Y-face)', 'C2 (-Z, Z-face)', 'C3 (-X, Y-face)', 'C4 (-X, Z-face)']
        
        results_data = {
            'Configuration': configs,
            'Energy (W-hr)': np.random.uniform(300, 700, 4),
            'Imaging Events': np.random.randint(15, 25, 4),
            'SOC Margin (%)': np.random.uniform(20, 40, 4),
            'Power Margin (%)': np.random.uniform(25, 45, 4),
            'Feasibility': ['Feasible', 'Feasible', 'Infeasible', 'Feasible']
        }
        
        df_results = pd.DataFrame(results_data)
        
        st.markdown("### Configuration Performance Comparison")
        st.dataframe(df_results, use_container_width=True)
        
        # Performance visualization
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        
        # Energy comparison
        colors = ['green' if f == 'Feasible' else 'red' for f in df_results['Feasibility']]
        axes[0,0].bar(df_results['Configuration'], df_results['Energy (W-hr)'], color=colors)
        axes[0,0].set_title('Energy Consumption by Configuration')
        axes[0,0].set_ylabel('Energy (W-hr)')
        axes[0,0].tick_params(axis='x', rotation=45)
        
        # Imaging events
        axes[0,1].bar(df_results['Configuration'], df_results['Imaging Events'], color=colors)
        axes[0,1].set_title('Imaging Events by Configuration')
        axes[0,1].set_ylabel('Number of Events')
        axes[0,1].tick_params(axis='x', rotation=45)
        
        # SOC Margin
        axes[1,0].bar(df_results['Configuration'], df_results['SOC Margin (%)'], color=colors)
        axes[1,0].set_title('SOC Margin by Configuration')
        axes[1,0].set_ylabel('Margin (%)')
        axes[1,0].axhline(y=0, color='red', linestyle='--', alpha=0.5)
        axes[1,0].tick_params(axis='x', rotation=45)
        
        # Radar chart for best configuration
        best_idx = df_results['Energy (W-hr)'].idxmin()
        metrics = ['Energy', 'Imaging', 'SOC Margin', 'Power Margin']
        values = [
            (700 - df_results.loc[best_idx, 'Energy (W-hr)']) / 400 * 100,  # Normalize
            df_results.loc[best_idx, 'Imaging Events'] / 25 * 100,
            df_results.loc[best_idx, 'SOC Margin (%)'],
            df_results.loc[best_idx, 'Power Margin (%)']
        ]
        
        angles = np.linspace(0, 2*np.pi, len(metrics), endpoint=False).tolist()
        angles += angles[:1]
        values += values[:1]
        metrics += metrics[:1]
        
        ax = axes[1,1]
        ax.plot(angles, values, 'o-', linewidth=2)
        ax.fill(angles, values, alpha=0.25)
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(metrics[:-1])
        ax.set_ylim(0, 100)
        ax.set_title(f'Best Configuration: {df_results.loc[best_idx, "Configuration"]}')
        ax.grid(True)
        
        plt.tight_layout()
        st.pyplot(fig)
        
        # Results summary
        st.markdown("### Results Summary")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            best_config = df_results.loc[df_results['Energy (W-hr)'].idxmin(), 'Configuration']
            st.metric("Most Energy Efficient", best_config)
        
        with col2:
            max_events_config = df_results.loc[df_results['Imaging Events'].idxmax(), 'Configuration']
            st.metric("Most Imaging Events", max_events_config)
        
        with col3:
            feasible_count = len(df_results[df_results['Feasibility'] == 'Feasible'])
            st.metric("Feasible Configurations", f"{feasible_count}/4")
        
        # Export results
        st.markdown("### Export Results")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # JSON export
            json_str = df_results.to_json(orient='records', indent=2)
            st.download_button(
                label="📥 Download Results (JSON)",
                data=json_str,
                file_name=f"adcs_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
        
        with col2:
            # CSV export
            csv_str = df_results.to_csv(index=False)
            st.download_button(
                label="📥 Download Results (CSV)",
                data=csv_str,
                file_name=f"adcs_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #6B7280;">
    <p>CubeSat ADCS Optimization Methodology Dashboard • Powered by Streamlit</p>
    <p>Mixed-Integer Nonlinear Programming for Geometric Configuration and Operational Scheduling</p>
</div>
""", unsafe_allow_html=True)
