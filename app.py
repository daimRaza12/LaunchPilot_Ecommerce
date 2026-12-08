import streamlit as st
import pandas as pd
import numpy as np
import math
from statistics import NormalDist
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="LaunchPilot - Multi-Agent Product Launch Dashboard",
    page_icon="🛒",
    layout="wide"
)

# Helper to load dataset safely
def load_data(filename):
    data_dir = Path("launchpilot_data")
    if (data_dir / filename).exists():
        return pd.read_csv(data_dir / filename)
    return None

# Main Title
st.title("🛒 LaunchPilot Dashboard")
st.subheader("Interactive E-Commerce Product Launch Panel powered by CrewAI & Groq")

# Sidebar Information
st.sidebar.image("https://img.icons8.com/clouds/100/000000/rocket.png", width=100)
st.sidebar.markdown("### About LaunchPilot")
st.sidebar.info(
    "This application visualizes and expands on the hierarchical multi-agent system "
    "designed to optimize product launches. Adjust the options below to run custom evaluations."
)

# Tab Setup
tabs = st.tabs([
    "📋 Consolidated Launch Plan",
    "💲 Pricing & Unit Economics",
    "📦 Demand & Supply Planning",
    "📊 Competitor & Keyword Data",
    "🧠 Agent Architecture"
])

# TAB 1: Consolidated Launch Plan
with tabs[0]:
    st.header("Consolidated Product Launch Plan")
    report_path = Path("launch_plan.md")
    if report_path.exists():
        st.markdown(report_path.read_text())
    else:
        st.warning("Launch plan file ('launch_plan.md') not found. Please run the execution pipeline in your environment first!")

# TAB 2: Dynamic Unit Economics
with tabs[1]:
    st.header("💲 Interactive Unit Economics")
    st.write("Adjust the interactive sliders below to evaluate candidate pricing strategies for **AquaNest ThermoSmart 32oz**.")
    
    # Inputs
    col1, col2 = st.columns(2)
    with col1:
        target_price = st.slider("Target Retail Price ($)", 15.0, 60.0, 32.99, 0.50)
        monthly_expected_units = st.number_input("Expected Monthly Sales (Units)", 100, 5000, 1000, 100)
    with col2:
        target_tacos = st.slider("Target TACoS (Ad spend % of revenue)", 0.05, 0.30, 0.12, 0.01)
        unit_cost = st.number_input("Supplier Unit Cost ($)", 1.0, 50.0, 9.80, 0.10)
        
    # Calculation variables matching PRODUCT
    inbound_freight = 1.20
    fulfillment_fee = 5.40
    referral_fee_pct = 0.15
    return_rate_pct = 0.04
    
    # Math
    landed = unit_cost + inbound_freight
    referral = target_price * referral_fee_pct
    returns = target_price * return_rate_pct
    pre_ad = target_price - landed - fulfillment_fee - referral - returns
    ads = target_price * target_tacos
    profit = pre_ad - ads
    margin_pct = (profit / target_price) * 100
    total_monthly_profit = profit * monthly_expected_units
    
    # Metrics display
    st.markdown("---")
    m_col1, m_col2, m_col3, m_col4 = st.columns(4)
    m_col1.metric("Landed Cost / Unit", f"${landed:.2f}")
    m_col2.metric("Net Profit / Unit (After Ads)", f"${profit:.2f}")
    m_col3.metric("Net Margin (%)", f"{margin_pct:.1f}%", delta="Healthy (>= 15%)" if margin_pct >= 15 else "Low Margin (< 15%)")
    m_col4.metric("Est. Monthly Profit", f"${total_monthly_profit:,.2f}")

# TAB 3: Demand & Supply Planning
with tabs[2]:
    st.header("📦 Inventory & Safety Stock Optimization")
    st.write("Compute the safety stock, reorder point (ROP), and Economic Order Quantity (EOQ).")
    
    col1, col2 = st.columns(2)
    with col1:
        avg_demand = st.number_input("Average Monthly Demand (Units)", 100, 5000, 900, 50)
        lead_time = st.slider("Supplier Lead Time (Days)", 15, 120, 45, 5)
    with col2:
        demand_std = st.number_input("Demand Std Deviation (Monthly)", 10, 1000, 150, 10)
        service_level = st.select_slider("Desired Service Level (In-stock Probability)", options=[0.80, 0.85, 0.90, 0.95, 0.98, 0.99], value=0.95)

    # Mathematical model matching InventoryOptimizerTool
    d_annual = avg_demand * 12
    h_cost = (9.80 + 1.20) * 0.25 # holding cost
    eoq = math.sqrt(2 * d_annual * 350 / h_cost)
    lt_months = lead_time / 30
    z = NormalDist().inv_cdf(service_level)
    safety = z * demand_std * math.sqrt(lt_months)
    rop = avg_demand * lt_months + safety
    
    st.markdown("---")
    inv1, inv2, inv3 = st.columns(3)
    inv1.metric("Economic Order Quantity (EOQ)", f"{round(eoq)} units")
    inv2.metric("Calculated Safety Stock", f"{round(safety)} units")
    inv3.metric("Reorder Point (ROP)", f"{round(rop)} units", help="Place next purchase order when stock falls below this amount")

# TAB 4: Core Data Analysis
with tabs[3]:
    st.header("📊 Market & Customer Datasets")
    
    # Load datasets
    comp_df = load_data("competitors.csv")
    kw_df = load_data("keywords.csv")
    reviews_df = load_data("reviews.csv")
    
    if comp_df is not None:
        st.subheader("Competitor Landscape")
        st.dataframe(comp_df, use_container_width=True)
        
    if kw_df is not None:
        st.subheader("High-Priority SEO Keywords")
        st.dataframe(kw_df.sort_values(by="monthly_search_volume", ascending=False), use_container_width=True)

    if reviews_df is not None:
        st.subheader("Customer Voice Analysis Sample")
        st.dataframe(reviews_df.head(15), use_container_width=True)

# TAB 5: System Architecture
with tabs[4]:
    st.header("🧠 Hierarchical Multi-Agent Crew Design")
    st.write("This system utilizes a **Manager-Worker (Hierarchical) Process** to synthesize independent analyses:")
    st.code("""
                             [👔 Head of E-Commerce Launch (Manager)]
                                               │
         ┌──────────────────────┬──────────────┼──────────────┬──────────────────────┐
         ▼                      ▼              ▼              ▼                      ▼
    [📈 Market Analyst]   [🗣️ Customer Voice] [💲 Pricing]   [📦 Supply Planner]   [✍️ Copywriter]
    - Search Trends       - Sentiment Miner  - Profit Calc   - Forecasting         - SEO Listings
    """)
    st.markdown("""
    - **Manager Agent**: Coordinates tasks, performs quality audits, structures the final Go/No-Go release strategy.
    - **Collaborative Workflows**: Pain points harvested by the Customer Voice Specialist dynamically alter the Pricing margins (value premium justification) and Listing structure.
    """)
