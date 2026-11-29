"""
ROUTEX - Smart Courier & Logistics Optimization Platform
Design & Analysis of Algorithms (DAA) Capstone Project • 100 Marks Comprehensive Implementation
Tagline: "Smarter Packing. Shorter Routes. Faster Deliveries."

Author: Senior Full-Stack DAA Engineer
Tech Stack: Python 3, Streamlit, Pandas, Plotly, NetworkX, Matplotlib, ReportLab
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import time
import os

from core.parcel_manager import ParcelManager
from core.graph_manager import GraphManager
from core.courier_engine import CourierOptimizationEngine
from algorithms.merge_sort import sort_parcels_with_trace
from algorithms.knapsack import solve_knapsack_01
from algorithms.dijkstra import dijkstra_shortest_paths, reconstruct_path
from algorithms.nearest_neighbour import nearest_neighbour_tsp
from analytics.benchmarking import run_scalability_benchmarks
from analytics.performance_charts import (
    build_scalability_plotly_figure,
    build_matplotlib_comparison_figure
)
from testing.test_algorithms import run_comprehensive_test_suite
from reports.report_generator import generate_pdf_report, generate_csv_report
from components.sidebar import render_sidebar
from components.charts import render_overview_charts, render_route_map_plotly

# ---------------------------------------------------------
# Page Setup & Enterprise SaaS Styling
# ---------------------------------------------------------
st.set_page_config(
    page_title="ROUTEX | Smart Courier Optimization Platform",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Enterprise SaaS Styling with Dark & Light Theme Support
def inject_theme_css(is_dark: bool):
    if is_dark:
        bg_app = "#0B0F19"
        bg_sidebar = "#0F172A"
        bg_card = "#131B2E"
        border_card = "#1E293B"
        text_primary = "#FFFFFF"
        text_secondary = "#94A3B8"
        text_body = "#F1F5F9"
        badge_bg = "#1E3A8A"
        badge_border = "#2563EB"
        badge_color = "#93C5FD"
        tab_bg = "#1E293B"
        tab_color = "#94A3B8"
        expander_bg = "#131B2E"
        shadow = "0 2px 4px rgba(0,0,0,0.3)"
    else:
        bg_app = "#F8FAFC"
        bg_sidebar = "#FFFFFF"
        bg_card = "#FFFFFF"
        border_card = "#E2E8F0"
        text_primary = "#0F172A"
        text_secondary = "#475569"
        text_body = "#1E293B"
        badge_bg = "#EFF6FF"
        badge_border = "#BFDBFE"
        badge_color = "#1D4ED8"
        tab_bg = "#F1F5F9"
        tab_color = "#475569"
        expander_bg = "#FFFFFF"
        shadow = "0 1px 3px rgba(15, 23, 42, 0.05)"

    css = f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        html, body, [class*="css"] {{
            font-family: 'Inter', sans-serif;
        }}
        
        .stApp {{
            background-color: {bg_app} !important;
            color: {text_body} !important;
        }}
        
        [data-testid="stSidebar"] {{
            background-color: {bg_sidebar} !important;
            border-right: 1px solid {border_card} !important;
        }}
        [data-testid="stSidebar"] p, 
        [data-testid="stSidebar"] span, 
        [data-testid="stSidebar"] label {{
            color: {text_body} !important;
        }}
        
        .saas-header {{
            background: {bg_card} !important;
            border: 1px solid {border_card} !important;
            border-radius: 12px;
            padding: 1.2rem 1.6rem;
            margin-bottom: 1.2rem;
            box-shadow: {shadow};
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .saas-title {{
            font-size: 1.7rem;
            font-weight: 800;
            color: {text_primary} !important;
            letter-spacing: -0.5px;
        }}
        .saas-tagline {{
            font-size: 0.85rem;
            color: {text_secondary} !important;
            font-weight: 500;
        }}
        .badge-capstone {{
            background: {badge_bg} !important;
            border: 1px solid {badge_border} !important;
            color: {badge_color} !important;
            padding: 6px 14px;
            border-radius: 9999px;
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        
        .kpi-card {{
            background: {bg_card} !important;
            border: 1px solid {border_card} !important;
            border-radius: 10px;
            padding: 14px 16px;
            box-shadow: {shadow};
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }}
        .kpi-card:hover {{
            transform: translateY(-2px);
        }}
        .kpi-label {{
            font-size: 0.75rem;
            font-weight: 700;
            color: {text_secondary} !important;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 4px;
        }}
        .kpi-value {{
            font-size: 1.45rem;
            font-weight: 800;
            color: {text_primary} !important;
            line-height: 1.2;
        }}
        
        .content-card {{
            background: {bg_card} !important;
            border: 1px solid {border_card} !important;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 1.2rem;
            box-shadow: {shadow};
        }}
        .content-card h4 {{
            color: {text_primary} !important;
        }}
        .content-header {{
            font-size: 1.25rem;
            font-weight: 800;
            color: {text_primary} !important;
            margin-bottom: 8px;
        }}
        
        h1, h2, h3, h4, h5, h6 {{
            color: {text_primary} !important;
        }}
        p, span, div.stMarkdown {{
            color: {text_body};
        }}
        label, [data-testid="stWidgetLabel"] p {{
            color: {text_primary} !important;
            font-weight: 600 !important;
        }}
        
        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px;
        }}
        .stTabs [data-baseweb="tab"] {{
            height: 44px;
            white-space: pre-wrap;
            background-color: {tab_bg} !important;
            color: {tab_color} !important;
            border-radius: 8px !important;
            padding: 10px 16px;
            font-weight: 600;
        }}
        .stTabs [aria-selected="true"] {{
            background-color: #2563EB !important;
            color: #FFFFFF !important;
        }}
        
        [data-testid="stExpander"] {{
            background-color: {expander_bg} !important;
            border: 1px solid {border_card} !important;
            border-radius: 8px;
        }}
        [data-testid="stExpander"] summary span {{
            color: {text_primary} !important;
            font-weight: 600;
        }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


# ---------------------------------------------------------
# Application State Initialization
# ---------------------------------------------------------
if "parcel_manager" not in st.session_state:
    st.session_state.parcel_manager = ParcelManager()

if "graph_manager" not in st.session_state:
    st.session_state.graph_manager = GraphManager()

if "benchmark_data" not in st.session_state:
    st.session_state.benchmark_data = None

if "test_results" not in st.session_state:
    # Run test suite once on startup so reports and testing centre have immediate verified evidence
    st.session_state.test_results = run_comprehensive_test_suite()

pm: ParcelManager = st.session_state.parcel_manager
gm: GraphManager = st.session_state.graph_manager
engine = CourierOptimizationEngine(pm, gm)

# ---------------------------------------------------------
# Sidebar & Global Configuration
# ---------------------------------------------------------
sidebar_config = render_sidebar(len(pm.get_all()), capacity_default=50)
active_module = sidebar_config["module"]
vehicle_cap = sidebar_config["capacity"]
sort_key = sidebar_config["sort_criterion"]
return_flag = sidebar_config["return_trip"]
is_dark = sidebar_config.get("is_dark", True)

# Inject Dynamic Contrast Theme CSS (Dark / Light Mode)
inject_theme_css(is_dark)

# Execute Full 4-Stage Optimization Pipeline
pipeline_run = engine.run_pipeline(
    vehicle_capacity_kg=vehicle_cap,
    sort_criterion=sort_key,
    return_to_warehouse=return_flag
)

summary = pipeline_run["summary"]
timings = pipeline_run["timings_ms"]


# ---------------------------------------------------------
# Top Header Banner
# ---------------------------------------------------------
mode_text_color = "#94A3B8" if is_dark else "#475569"

st.markdown(f"""
<div class="saas-header">
    <div>
        <div class="saas-title">ROUTEX</div>
        <div class="saas-tagline">Smart Courier & Logistics Optimization Platform • Enterprise DAA Suite</div>
    </div>
    <div style="display: flex; gap: 10px; align-items: center;">
        <span class="badge-capstone">100 Marks Capstone</span>
        <span style="font-size: 0.8rem; font-weight: 600; color: {mode_text_color};">Active Mode: <b>{active_module}</b></span>
    </div>
</div>
""", unsafe_allow_html=True)


# =========================================================
# MODULE 1: OVERVIEW DASHBOARD
# =========================================================
if active_module == "1. Overview Dashboard":
    st.markdown('<div class="content-header">Operational KPI Summary</div>', unsafe_allow_html=True)

    # 10 Real Operational KPIs
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Incoming Parcels</div>
            <div class="kpi-value">{summary['total_incoming']}</div>
            <div class="kpi-sub" style="color: #64748B;">Total Backlog</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">High Priority</div>
            <div class="kpi-value" style="color: #EF4444;">{summary['high_priority_count']}</div>
            <div class="kpi-sub" style="color: #EF4444;">Critical & High</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Loaded Parcels</div>
            <div class="kpi-value" style="color: #10B981;">{summary['selected_count']}</div>
            <div class="kpi-sub" style="color: #10B981;">Optimal 0/1 Knapsack</div>
        </div>
        """, unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Postponed Parcels</div>
            <div class="kpi-value" style="color: #F59E0B;">{summary['rejected_count']}</div>
            <div class="kpi-sub" style="color: #F59E0B;">Capacity Gated</div>
        </div>
        """, unsafe_allow_html=True)
    with c5:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Vehicle Capacity</div>
            <div class="kpi-value">{vehicle_cap} <span style="font-size:0.9rem;">kg</span></div>
            <div class="kpi-sub" style="color: #2563EB;">Max Payload W</div>
        </div>
        """, unsafe_allow_html=True)

    c6, c7, c8, c9, c10 = st.columns(5)
    with c6:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Utilized Weight</div>
            <div class="kpi-value">{summary['total_weight_loaded']:.0f} <span style="font-size:0.9rem;">kg</span></div>
            <div class="kpi-sub">{(summary['total_weight_loaded']/max(1, vehicle_cap))*100:.1f}% Filled</div>
        </div>
        """, unsafe_allow_html=True)
    with c7:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Remaining Space</div>
            <div class="kpi-value">{summary['remaining_capacity']:.0f} <span style="font-size:0.9rem;">kg</span></div>
            <div class="kpi-sub" style="color: #64748B;">Spare Margin</div>
        </div>
        """, unsafe_allow_html=True)
    with c8:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Delivery Stops</div>
            <div class="kpi-value">{summary['delivery_locations_count']}</div>
            <div class="kpi-sub">Deduplicated Zones</div>
        </div>
        """, unsafe_allow_html=True)
    with c9:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Total Tour Distance</div>
            <div class="kpi-value">{summary['total_route_distance_km']:.1f} <span style="font-size:0.9rem;">km</span></div>
            <div class="kpi-sub">NN TSP Metric Tour</div>
        </div>
        """, unsafe_allow_html=True)
    with c10:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Algorithm Runtime</div>
            <div class="kpi-value" style="color: #6366F1;">{summary['total_runtime_ms']:.3f} <span style="font-size:0.85rem;">ms</span></div>
            <div class="kpi-sub" style="color: #6366F1;">Pure Manual Pipeline</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    # 4 Real Operational Charts
    fig_prio, fig_weight, fig_status, fig_runtime = render_overview_charts(
        pipeline_run["raw_parcels"],
        pipeline_run["selected_parcels"],
        pipeline_run["rejected_parcels"],
        timings,
        is_dark=is_dark
    )

    ch1, ch2 = st.columns(2)
    with ch1:
        st.plotly_chart(fig_prio, use_container_width=True)
        st.plotly_chart(fig_status, use_container_width=True)
    with ch2:
        st.plotly_chart(fig_weight, use_container_width=True)
        st.plotly_chart(fig_runtime, use_container_width=True)


# =========================================================
# MODULE 2: PARCEL MANAGEMENT
# =========================================================
elif active_module == "2. Parcel Management":
    st.markdown('<div class="content-header">Module 2: Parcel Inventory & CRUD Management</div>', unsafe_allow_html=True)
    st.write("Manage incoming parcels with validation, live search, multi-attribute filtering, and CSV import/export.")

    crud_tab1, crud_tab2, crud_tab3, crud_tab4 = st.tabs([
        "📋 Parcel Directory",
        "➕ Add New Parcel",
        "✏️ Edit / Delete Parcel",
        "📤 CSV Import / Export"
    ])

    with crud_tab1:
        f_col1, f_col2, f_col3 = st.columns([2, 1, 1])
        search_query = f_col1.text_input("🔍 Search by Parcel ID, Customer, or Zone", "")
        prio_filter = f_col2.selectbox("Filter Priority", ["All", "Critical", "High", "Medium", "Low"])
        node_options = ["All"] + list(gm.nodes.keys())
        node_filter = f_col3.selectbox("Filter Zone Node", node_options)

        filtered_parcels = pm.search_and_filter(search_query, prio_filter, node_filter)
        df_display = pd.DataFrame(filtered_parcels)

        st.caption(f"Showing {len(filtered_parcels)} of {len(pm.get_all())} total parcel records:")
        if not df_display.empty:
            st.dataframe(
                df_display,
                use_container_width=True,
                column_config={
                    "parcel_id": "Tracking ID",
                    "customer_name": "Customer Name",
                    "delivery_location": "Delivery Address / Area",
                    "delivery_node": "Network Node",
                    "weight": st.column_config.NumberColumn("Weight", format="%d kg"),
                    "deadline": st.column_config.NumberColumn("Deadline", format="%.1f hrs"),
                    "priority": "Priority Level",
                    "priority_value": st.column_config.NumberColumn("Priority Value", format="%.0f pts")
                }
            )
        else:
            st.info("No parcels match your current search and filter criteria.")

    with crud_tab2:
        st.markdown("##### Register a New Incoming Parcel")
        with st.form("add_parcel_form"):
            ac1, ac2 = st.columns(2)
            new_id = ac1.text_input("Parcel ID *", f"PKG-{1000 + len(pm.get_all()) + 1}")
            new_cust = ac2.text_input("Customer Name *", "Kavya Singhania")

            ac3, ac4 = st.columns(2)
            zone_choices = [k for k in gm.nodes.keys() if k != gm.warehouse]
            new_node = ac3.selectbox("Delivery Zone Node *", zone_choices)
            new_loc = ac4.text_input("Location Description", f"{gm.nodes[new_node]['name']}")

            ac5, ac6, ac7, ac8 = st.columns(4)
            new_wt = ac5.number_input("Weight (kg) *", min_value=1, max_value=100, value=6)
            new_dl = ac6.number_input("Deadline (Hours) *", min_value=0.5, max_value=48.0, value=4.0, step=0.5)
            new_prio = ac7.selectbox("Priority *", ["Critical", "High", "Medium", "Low"], index=1)
            new_val = ac8.number_input("Priority Value (Score) *", min_value=1.0, max_value=500.0, value=150.0)

            submitted = st.form_submit_button("➕ Add Parcel to Inventory", type="primary")
            if submitted:
                payload = {
                    "parcel_id": new_id,
                    "customer_name": new_cust,
                    "delivery_location": new_loc,
                    "delivery_node": new_node,
                    "weight": new_wt,
                    "deadline": new_dl,
                    "priority": new_prio,
                    "priority_value": new_val
                }
                success, msg = pm.add_parcel(payload)
                if success:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(f"Validation Error: {msg}")

    with crud_tab3:
        st.markdown("##### Modify or Remove an Existing Parcel")
        all_p = pm.get_all()
        p_ids = [p["parcel_id"] for p in all_p]
        target_id = st.selectbox("Select Parcel to Edit or Delete", p_ids)
        target_parcel = pm.get_by_id(target_id)

        if target_parcel:
            ec1, ec2 = st.columns(2)
            with ec1:
                st.markdown("###### Update Attributes")
                with st.form("edit_parcel_form"):
                    e_cust = st.text_input("Customer Name", target_parcel["customer_name"])
                    e_node = st.selectbox("Delivery Node", [k for k in gm.nodes if k != gm.warehouse], index=list(gm.nodes.keys()).index(target_parcel["delivery_node"]) if target_parcel["delivery_node"] in gm.nodes else 0)
                    e_loc = st.text_input("Location Name", target_parcel["delivery_location"])
                    e_wt = st.number_input("Weight (kg)", min_value=1, max_value=100, value=int(target_parcel["weight"]))
                    e_dl = st.number_input("Deadline (Hours)", min_value=0.5, max_value=48.0, value=float(target_parcel["deadline"]), step=0.5)
                    e_prio = st.selectbox("Priority", ["Critical", "High", "Medium", "Low"], index=["Critical", "High", "Medium", "Low"].index(target_parcel.get("priority", "Medium")))
                    e_val = st.number_input("Priority Value", min_value=1.0, max_value=500.0, value=float(target_parcel["priority_value"]))

                    save_btn = st.form_submit_button("💾 Save Changes", type="primary")
                    if save_btn:
                        updated = {
                            "customer_name": e_cust,
                            "delivery_node": e_node,
                            "delivery_location": e_loc,
                            "weight": e_wt,
                            "deadline": e_dl,
                            "priority": e_prio,
                            "priority_value": e_val
                        }
                        ok, msg = pm.update_parcel(target_id, updated)
                        if ok:
                            st.success(msg)
                            st.rerun()
                        else:
                            st.error(msg)

            with ec2:
                st.markdown("###### Danger Zone")
                st.warning(f"Deleting parcel **{target_id}** will permanently remove it from dispatch calculations.")
                if st.button(f"🗑️ Delete Parcel {target_id}", type="secondary"):
                    ok, msg = pm.delete_parcel(target_id)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

    with crud_tab4:
        st.markdown("##### CSV Batch Import and Export")
        up_col, down_col = st.columns(2)

        with up_col:
            st.markdown("###### Upload CSV Dataset")
            uploaded_csv = st.file_uploader("Upload CSV file", type=["csv"])
            if uploaded_csv is not None:
                text_content = uploaded_csv.getvalue().decode("utf-8")
                success_count, err_count, errors = pm.import_from_csv(text_content)
                if success_count > 0:
                    st.success(f"Successfully loaded {success_count} parcels into system!")
                if err_count > 0:
                    st.warning(f"Skipped {err_count} invalid rows:")
                    for e in errors[:5]:
                        st.caption(f"• {e}")
                if st.button("Apply & Recalculate"):
                    st.rerun()

        with down_col:
            st.markdown("###### Download Current Parcel Inventory")
            csv_str = pm.export_to_csv()
            st.download_button(
                label="📥 Download Parcels as CSV",
                data=csv_str,
                file_name=f"routex_parcels_{time.strftime('%Y%m%d_%H%M')}.csv",
                mime="text/csv",
                type="primary"
            )


# =========================================================
# MODULE 3: SORTING AND PRIORITIZATION
# =========================================================
elif active_module == "3. Sorting & Prioritization":
    st.markdown('<div class="content-header">Module 3: Parcel Prioritization using Merge Sort (Divide & Conquer)</div>', unsafe_allow_html=True)
    st.markdown(r"""
    **Algorithmic Paradigm:** Divide and Conquer.  
    Merge Sort recursively divides the unsorted parcel list into single-element subproblems in $O(\log n)$ recursive depth, 
    then systematically merges them into sorted arrays in $O(n)$ time per level.
    - **Theoretical Complexity:** $\Theta(n \log n)$ Best, Average, and Worst case.
    - **Auxiliary Space:** $O(n)$ with guaranteed stability (tied elements preserve original arrival sequence).
    """)

    sort_stats = pipeline_run["sort_stats"]
    s_col1, s_col2, s_col3, s_col4 = st.columns(4)
    s_col1.metric("Sort Criterion", sort_key.replace("_", " ").title())
    s_col2.metric("Merge Sort Runtime", f"{timings['merge_sort']:.4f} ms")
    s_col3.metric("Element Comparisons", f"{sort_stats['comparisons']}")
    s_col4.metric("Recursive Splits", f"{sort_stats['splits']}")

    st.markdown("---")

    # Side-by-Side Original vs Sorted Order
    col_orig, col_sorted = st.columns(2)
    with col_orig:
        st.markdown("##### 📥 Original Incoming Order")
        df_orig = pd.DataFrame(pipeline_run["raw_parcels"])[["parcel_id", "deadline", "priority", "priority_value", "weight"]]
        st.dataframe(df_orig, use_container_width=True, height=350)

    with col_sorted:
        st.markdown(f"##### 📤 Sorted Priority Order (By {sort_key.replace('_', ' ').title()})")
        df_sort = pd.DataFrame(pipeline_run["sorted_parcels"])[["parcel_id", "deadline", "priority", "priority_value", "weight"]]
        st.dataframe(df_sort, use_container_width=True, height=350)

    st.markdown("---")
    st.markdown("##### 🔍 Algorithmic Trace & Intermediate Merge Stages")
    st.write("Inspect how the divide-and-conquer recursion tree divided and merged the sub-arrays:")

    stages = pipeline_run.get("merge_stages", [])
    if stages:
        stage_df = pd.DataFrame([
            {
                "Stage": idx + 1,
                "Type": s["stage_type"].upper(),
                "Depth": s["depth"],
                "Details": f"Merged {len(s['left_ids'])} left + {len(s['right_ids'])} right -> {len(s['merged_ids'])} elements"
                if s["stage_type"] == "merge" else f"Split {s['original_len']} into {s['left_len']} and {s['right_len']}"
            }
            for idx, s in enumerate(stages[:20])
        ])
        st.dataframe(stage_df, use_container_width=True)
        if len(stages) > 20:
            st.caption(f"Showing first 20 of {len(stages)} total recursive stages.")

    with st.expander("📖 Step-by-Step Code Walkthrough: Manual Merge Sort"):
        st.code("""
# Manual Merge Sort Implementation (Divide & Conquer)
def merge(left, right, key, reverse=False):
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        condition = (left[i][key] >= right[j][key]) if reverse else (left[i][key] <= right[j][key])
        if condition:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged

def merge_sort(items, key, reverse=False):
    if len(items) <= 1:
        return items
    mid = len(items) // 2
    left = merge_sort(items[:mid], key, reverse)
    right = merge_sort(items[mid:], key, reverse)
    return merge(left, right, key, reverse)
        """, language="python")


# =========================================================
# MODULE 4: PACKAGE OPTIMIZATION (KNAPSACK)
# =========================================================
elif active_module == "4. Package Optimization (Knapsack)":
    st.markdown('<div class="content-header">Module 4: Vehicle Payload Optimization using 0/1 Knapsack (Dynamic Programming)</div>', unsafe_allow_html=True)
    st.markdown(f"""
    **Algorithmic Paradigm:** Dynamic Programming (Bottom-Up Tabulation & Backtracking).  
    Determines the exact subset of parcels that maximizes cumulative priority value without exceeding vehicle payload $W = {vehicle_cap}\\text{{ kg}}$.
    - **Recurrence Relation:**
      $$DP[i][w] = \\max(DP[i-1][w], \\ DP[i-1][w - w_i] + v_i) \\quad \\text{{for }} w \\ge w_i$$
    - **Theoretical Complexity:** Time $\\Theta(n \\cdot W)$, Space $\\Theta(n \\cdot W)$.
    - **Discrete 0/1 Constraint:** Every parcel must either be loaded completely ($x_i = 1$) or rejected ($x_i = 0$).
    """)

    knap = pipeline_run["knapsack_result"]
    k_col1, k_col2, k_col3, k_col4 = st.columns(4)
    k_col1.metric("Selected / Total", f"{len(knap['selected_parcels'])} / {len(pipeline_run['raw_parcels'])}")
    k_col2.metric("Payload Utilization", f"{knap['total_weight']:.0f} / {vehicle_cap} kg", f"{knap['stats']['utilization_pct']}%")
    k_col3.metric("Total Priority Value", f"{knap['total_value']:.1f} pts")
    k_col4.metric("Knapsack Runtime", f"{timings['knapsack_dp']:.4f} ms")

    st.progress(min(1.0, knap["total_weight"] / max(1, vehicle_cap)))

    if knap.get("edge_case_notices"):
        for note in knap["edge_case_notices"]:
            st.info(f"ℹ️ {note}")

    col_sel, col_rej = st.columns(2)
    with col_sel:
        st.markdown(f"##### ✅ Selected Parcels (Loaded in Vehicle - {len(knap['selected_parcels'])})")
        if knap["selected_parcels"]:
            st.dataframe(pd.DataFrame(knap["selected_parcels"])[["parcel_id", "customer_name", "delivery_node", "weight", "priority_value", "deadline"]], use_container_width=True)
        else:
            st.warning("No parcels fit in the vehicle capacity!")

    with col_rej:
        st.markdown(f"##### ⏳ Rejected Parcels (Postponed / Exceeds Capacity - {len(knap['rejected_parcels'])})")
        if knap["rejected_parcels"]:
            st.dataframe(pd.DataFrame(knap["rejected_parcels"])[["parcel_id", "customer_name", "delivery_node", "weight", "priority_value", "deadline"]], use_container_width=True)
        else:
            st.success("All parcels fit within vehicle capacity!")

    st.markdown("---")
    st.markdown("##### 📊 Actual 2D Dynamic Programming Tabulation Table")
    st.write(f"Displaying computed state values $DP[i][w]$ (Total cells computed: {knap['stats']['cells_computed']}):")

    dp_matrix = knap["dp_table"]
    # Slice a readable window of the DP table
    max_rows = min(15, len(dp_matrix))
    max_cols = min(25, vehicle_cap + 1)
    dp_slice = [row[:max_cols] for row in dp_matrix[:max_rows]]
    labels = knap.get("item_labels", [f"Item {i}" for i in range(len(dp_matrix))])[:max_rows]

    df_dp = pd.DataFrame(
        dp_slice,
        columns=[f"W={c}" for c in range(max_cols)],
        index=labels
    )
    st.dataframe(df_dp, use_container_width=True)
    st.caption("Rows: Parcels considered (1..i), Columns: Sub-capacities (0..w). Table entries show maximum achievable priority value.")


# =========================================================
# MODULE 5: DELIVERY GRAPH AND ROUTE OPTIMIZATION
# =========================================================
elif active_module == "5. Delivery Graph & Routing":
    st.markdown('<div class="content-header">Module 5: Road Network Shortest Paths & Delivery Route (Dijkstra + Nearest Neighbour TSP)</div>', unsafe_allow_html=True)
    st.markdown("""
    **Algorithmic Workflow:**
    1. **Dijkstra's Algorithm ($O((V+E)\\log V)$):** Determines true shortest physical road paths from the warehouse depot to all customer locations using a priority queue min-heap.
    2. **Nearest Neighbour TSP Approximation ($O(K^2)$):** Starts at the warehouse, greedily hops to the closest unvisited package location using the Dijkstra distance matrix, and returns to depot.
    3. **Deduplication:** Multiple packages addressed to the same delivery zone are visited exactly once.
    """)

    tsp_data = pipeline_run["tsp_result"]
    r_col1, r_col2, r_col3, r_col4 = st.columns(4)
    r_col1.metric("Total Route Distance", f"{tsp_data['total_distance']:.2f} km")
    r_col2.metric("Total Legs Count", f"{len(tsp_data['legs'])}")
    r_col3.metric("Dijkstra Matrix Runtime", f"{timings['dijkstra']:.4f} ms")
    r_col4.metric("Nearest Neighbour Runtime", f"{timings['tsp_nearest_neighbour']:.4f} ms")

    st.markdown("---")

    # Interactive Graph Route Map
    map_col, manifest_col = st.columns([3, 2])
    with map_col:
        st.markdown("##### 🗺️ City Delivery Network & Active TSP Trajectory")
        fig_map = render_route_map_plotly(
            gm.nodes,
            gm.edges,
            gm.warehouse,
            tsp_data["full_road_path"],
            pipeline_run["selected_nodes"],
            is_dark=is_dark
        )
        st.plotly_chart(fig_map, use_container_width=True)

    with manifest_col:
        st.markdown("##### 📋 Turn-by-Turn Delivery Manifest")
        st.markdown(f"**Tour Sequence:** `{' ➔ '.join(tsp_data['ordered_route'])}`")

        if tsp_data["legs"]:
            m_rows = []
            for leg in tsp_data["legs"]:
                m_rows.append({
                    "Leg": f"Leg #{leg['leg_number']}",
                    "From": leg["from_node"],
                    "To": leg["to_node"],
                    "Dist (km)": f"{leg['distance_km']} km",
                    "Road Sequence": " ➔ ".join(leg.get("road_path", []))
                })
            st.dataframe(pd.DataFrame(m_rows), use_container_width=True, height=450)
        else:
            st.info("No delivery stops selected for routing.")

    st.markdown("---")
    st.markdown("##### 🛠️ Graph Customization: Modify Road Distances & Add Delivery Locations")
    g_tab1, g_tab2, g_tab3 = st.tabs([
        "📍 Point-to-Point Dijkstra Path Finder",
        "🛣️ Modify Road Distance",
        "➕ Add New Delivery Location"
    ])

    with g_tab1:
        p1, p2 = st.columns(2)
        n_keys = list(gm.nodes.keys())
        src = p1.selectbox("Start Vertex (Source)", n_keys, index=0)
        dst = p2.selectbox("End Vertex (Target)", n_keys, index=min(2, len(n_keys)-1))

        if src and dst:
            dists, preds, d_stats = dijkstra_shortest_paths(gm.adjacency, src)
            shortest_dist = dists.get(dst, float("inf"))
            path_seq = reconstruct_path(preds, src, dst)
            st.write(f"**Shortest Physical Road Distance:** `{shortest_dist} km`")
            st.write(f"**Optimal Junction-by-Junction Path:** `{' ➔ '.join(path_seq)}`")
            st.caption(f"Dijkstra Operations: {d_stats['relaxations']} relaxations, {d_stats['heap_pops']} min-heap pops.")

    with g_tab2:
        st.write("Modify an existing edge weight or add a new road connection. The entire pipeline will recalculate dynamically.")
        with st.form("modify_edge_form"):
            e1, e2, e3 = st.columns(3)
            edge_u = e1.selectbox("Node U", n_keys, index=0)
            edge_v = e2.selectbox("Node V", n_keys, index=1)
            edge_dist = e3.number_input("New Distance (km)", min_value=0.5, max_value=100.0, value=5.0, step=0.5)

            up_edge_btn = st.form_submit_button("Update Road Distance", type="primary")
            if up_edge_btn:
                ok, msg = gm.update_road_distance(edge_u, edge_v, edge_dist)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

    with g_tab3:
        st.write("Add a new delivery zone to the road network.")
        with st.form("add_location_form"):
            loc_id = st.text_input("Location ID (Key)", f"Zone_Custom{len(gm.nodes)}")
            loc_name = st.text_input("Zone Full Name", "Outer Ring Science Park")
            cx, cy = st.columns(2)
            loc_x = cx.number_input("X Coordinate (0-100)", min_value=0, max_value=100, value=60)
            loc_y = cy.number_input("Y Coordinate (0-100)", min_value=0, max_value=100, value=75)
            connect_to = st.selectbox("Connect Road Edge To", n_keys)
            connect_dist = st.number_input("Road Distance to Connection (km)", min_value=0.5, max_value=50.0, value=6.5)

            add_loc_btn = st.form_submit_button("Add Delivery Location", type="primary")
            if add_loc_btn:
                ok, msg = gm.add_location(loc_id, loc_name, loc_x, loc_y, "commercial", connect_to, connect_dist)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)


# =========================================================
# MODULE 6: PERFORMANCE ANALYTICS
# =========================================================
elif active_module == "6. Performance Analytics":
    st.markdown('<div class="content-header">Module 6: Performance Analytics & Empirical Benchmarking</div>', unsafe_allow_html=True)
    st.markdown("""
    Measures and compares the actual computational scalability of all four algorithms across varying dataset sizes.
    Uses high-precision `time.perf_counter()` to obtain exact hardware execution measurements without fabricated values.
    """)

    if st.session_state.benchmark_data is None:
        st.info("Click the button below to initiate empirical benchmarks across dataset sizes (N = 10, 100, 500, 1000, 2000).")
        if st.button("▶ Run Full Benchmark Suite", type="primary"):
            with st.spinner("Benchmarking manual algorithms on varying dataset sizes..."):
                st.session_state.benchmark_data = run_scalability_benchmarks()
                st.rerun()
    else:
        bench_data = st.session_state.benchmark_data
        st.success(f"Benchmark results recorded at: {bench_data.get('timestamp')}")
        if st.button("🔄 Re-run Benchmark Suite"):
            with st.spinner("Re-measuring runtime benchmarks..."):
                st.session_state.benchmark_data = run_scalability_benchmarks()
                st.rerun()

        fig_sort, fig_knap, fig_route = build_scalability_plotly_figure(bench_data, is_dark=is_dark)

        # Plotly Line Charts
        p_c1, p_c2 = st.columns(2)
        with p_c1:
            st.plotly_chart(fig_sort, use_container_width=True)
            st.dataframe(pd.DataFrame(bench_data["merge_sort"]), use_container_width=True)

        with p_c2:
            st.plotly_chart(fig_knap, use_container_width=True)
            st.dataframe(pd.DataFrame(bench_data["knapsack"])[["size", "capacity", "measured_time_ms", "cell_computations"]], use_container_width=True)

        st.plotly_chart(fig_route, use_container_width=True)
        st.dataframe(pd.DataFrame(bench_data["routing"]), use_container_width=True)

        # Matplotlib High-Resolution Multi-Panel Figure
        st.markdown("---")
        st.markdown("##### 📈 Academic Multi-Panel Scalability Figure (Matplotlib)")
        st.write("Generated for academic papers and print documentation:")
        mpl_buf = build_matplotlib_comparison_figure(bench_data)
        st.image(mpl_buf, use_container_width=True)

        with st.expander("💡 Algorithmic Bottlenecks & Optimization Recommendations (Phase 4 Deliverable)"):
            st.markdown("""
            ### 1. Merge Sort ($O(N \\log N)$)
            - **Bottleneck:** Auxiliary array memory allocations during recursion slices.
            - **Optimization:** Use in-place merge sort or double-buffering ping-pong arrays to eliminate repeated memory reallocations.

            ### 2. 0/1 Knapsack Dynamic Programming ($O(N \\cdot W)$)
            - **Bottleneck:** Tabulation memory scales with payload capacity $W$.
            - **Optimization:** State space compression using 1D rolling array $DP[w]$ iterated backwards from $W$ down to $w_i$.

            ### 3. Dijkstra's Algorithm ($O((V+E)\\log V)$)
            - **Bottleneck:** Explores radially in all directions.
            - **Optimization:** Implement A* search with Euclidean heuristic $h(v) = \\text{dist}(v, \\text{target})$ or Contraction Hierarchies.

            ### 4. Nearest Neighbour TSP ($O(K^2)$)
            - **Bottleneck:** Greedy choices can create intersecting route paths.
            - **Optimization:** Implement 2-Opt local search post-processing to untangle crossing paths, reducing tour lengths by 5–12%.
            """)


# =========================================================
# MODULE 7: TESTING CENTRE
# =========================================================
elif active_module == "7. Testing Centre":
    st.markdown('<div class="content-header">Module 7: Automated Testing Centre (10 Comprehensive Suites)</div>', unsafe_allow_html=True)
    st.write("Verifies correctness against independent expected results and brute-force power set evaluations.")

    if st.button("🧪 Re-Run All Test Suites"):
        with st.spinner("Executing all 10 algorithm test suites..."):
            st.session_state.test_results = run_comprehensive_test_suite()
            st.rerun()

    test_res = st.session_state.test_results
    tc1, tc2, tc3 = st.columns(3)
    tc1.metric("Total Test Suites", f"{test_res['total']}")
    tc2.metric("Passed Tests", f"{test_res['passed']}", delta="100% Passed" if test_res['all_passed'] else None)
    tc3.metric("Failed Tests", f"{test_res['failed']}")

    st.markdown("---")
    st.markdown("##### 📋 Detailed Test Case Assertions & Ground-Truth Verification")

    for t in test_res["results"]:
        status_badge = "✅ PASSED" if t["passed"] else "❌ FAILED"
        with st.expander(f"{status_badge} • Test #{t['id']}: {t['name']} ({t['category']})"):
            st.markdown(f"**Description:** {t['description']}")
            st.markdown(f"**Expected Result:** `{t['expected']}`")
            st.markdown(f"**Actual Result:** `{t['actual']}`")
            st.info(f"💡 **Optimization Recommendation:** {t['optimization_tip']}")


# =========================================================
# MODULE 8: REPORTS AND DOCUMENTATION
# =========================================================
elif active_module == "8. Reports & Documentation":
    st.markdown('<div class="content-header">Module 8: Academic Capstone Reports & Export Studio</div>', unsafe_allow_html=True)
    st.write("Generate and download comprehensive evaluation reports in PDF and CSV formats.")

    rep_col1, rep_col2 = st.columns(2)

    with rep_col1:
        st.markdown("""
        <div class="content-card">
            <h4>📄 Formal PDF Academic Report</h4>
            <p style="color: #64748B; font-size: 0.85rem;">
                Generates a multi-page publication-quality PDF containing project abstract, KPI summary table, 
                asymptotic complexity analysis, 0/1 Knapsack allocation, TSP route manifest, and automated test results.
            </p>
        </div>
        """, unsafe_allow_html=True)

        pdf_bytes = generate_pdf_report(
            pipeline_run,
            st.session_state.test_results,
            st.session_state.benchmark_data
        )

        st.download_button(
            label="📥 Download Formal PDF Report",
            data=pdf_bytes,
            file_name=f"ROUTEX_Capstone_Report_{time.strftime('%Y%m%d')}.pdf",
            mime="application/pdf",
            type="primary"
        )

    with rep_col2:
        st.markdown("""
        <div class="content-card">
            <h4>📊 Data & Manifest CSV Export</h4>
            <p style="color: #64748B; font-size: 0.85rem;">
                Exports raw and computed operational datasets: KPI metrics, algorithm execution times, 
                selected parcel inventory, and turn-by-turn road route legs.
            </p>
        </div>
        """, unsafe_allow_html=True)

        csv_text = generate_csv_report(pipeline_run)

        st.download_button(
            label="📥 Download Comprehensive CSV Data",
            data=csv_text,
            file_name=f"ROUTEX_Dispatch_Data_{time.strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )

    st.markdown("---")
    st.markdown("##### 📖 Capstone Report Preview")
    rep_preview_tabs = st.tabs(["1. Problem & Architecture", "2. Asymptotic Complexity", "3. Active Route Manifest"])

    with rep_preview_tabs[0]:
        st.markdown(r"""
        ### Project Problem Formulation
        Modern urban courier dispatchers face two coupled optimization bottlenecks:
        1. **Payload Capacity Optimization (Box Selection):** Given a vehicle with finite maximum capacity $W$ and $N$ parcels, select the subset maximizing total utility.
        2. **Route Generation (Metric TSP):** Find the minimum-length closed tour departing from the central depot, visiting all selected customer locations, and returning to the depot.

        ### Four Core Algorithmic Paradigms:
        - **Divide & Conquer (Merge Sort):** Sorts parcels by deadline or priority in $\Theta(N \log N)$.
        - **Dynamic Programming (0/1 Knapsack):** Solves box packing in $\Theta(N \cdot W)$ using bottom-up 2D tabulation and backtracking.
        - **Greedy Graph Traversal (Dijkstra):** Calculates physical road network shortest paths in $O((V+E)\log V)$ with a min-heap.
        - **Approximation Technique (Nearest Neighbour TSP):** Solves NP-hard TSP tour generation within $O(\log K)$ of metric optimum in $\Theta(K^2)$.
        """)

    with rep_preview_tabs[1]:
        st.markdown("""
        | Algorithm | Paradigm | Time (Best) | Time (Avg) | Time (Worst) | Space |
        | :--- | :--- | :---: | :---: | :---: | :---: |
        | **Merge Sort** | Divide & Conquer | $\\Omega(N \\log N)$ | $\\Theta(N \\log N)$ | $O(N \\log N)$ | $O(N)$ |
        | **0/1 Knapsack** | Dynamic Programming | $\\Theta(N \\cdot W)$ | $\\Theta(N \\cdot W)$ | $\\Theta(N \\cdot W)$ | $\\Theta(N \\cdot W)$ |
        | **Dijkstra's** | Greedy Graph | $O(V \\log V)$ | $O((V+E)\\log V)$ | $O((V+E)\\log V)$ | $O(V+E)$ |
        | **Nearest Neighbour** | Greedy Approximation | $\\Theta(K^2)$ | $\\Theta(K^2)$ | $\\Theta(K^2)$ | $O(K)$ |
        """)

    with rep_preview_tabs[2]:
        st.dataframe(pd.DataFrame([
            {
                "Leg #": leg["leg_number"],
                "From": leg["from_node"],
                "To": leg["to_node"],
                "Distance": f"{leg['distance_km']} km",
                "Road Sequence": " ➔ ".join(leg.get("road_path", []))
            }
            for leg in pipeline_run["tsp_result"]["legs"]
        ]), use_container_width=True)
