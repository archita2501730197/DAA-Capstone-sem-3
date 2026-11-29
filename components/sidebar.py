"""
ROUTEX - Enterprise SaaS Sidebar Navigation Component
"""

import streamlit as st
from typing import Dict, Any


def render_sidebar(parcel_count: int, capacity_default: int = 50) -> Dict[str, Any]:
    """
    Renders the enterprise sidebar with theme selector, navigation, and global dispatch controls.
    """
    with st.sidebar:
        # Theme Selector Toggle
        st.markdown("<p style='font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 2px;'>APPEARANCE THEME</p>", unsafe_allow_html=True)
        theme_choice = st.radio(
            "Theme Mode",
            ["🌙 Dark Mode", "☀️ Light Mode"],
            index=0,
            label_visibility="collapsed"
        )
        is_dark = ("Dark" in theme_choice)

        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

        # SaaS Branding Header with dynamic contrast
        header_text_color = "#F8FAFC" if is_dark else "#0F172A"
        sub_text_color = "#94A3B8" if is_dark else "#475569"
        border_color = "#1E293B" if is_dark else "#E2E8F0"

        st.markdown(f"""
        <div style="padding: 10px 0 15px 0; border-bottom: 1px solid {border_color};">
            <div style="display: flex; align-items: center; gap: 10px;">
                <div style="background: linear-gradient(135deg, #2563EB, #0284C7); width: 38px; height: 38px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 1.2rem; color: white;">
                    R
                </div>
                <div>
                    <div style="font-size: 1.3rem; font-weight: 800; color: {header_text_color}; letter-spacing: 0.5px;">ROUTEX</div>
                    <div style="font-size: 0.72rem; color: {sub_text_color}; text-transform: uppercase; font-weight: 600;">Logistics Optimization</div>
                </div>
            </div>
            <div style="font-size: 0.75rem; color: {sub_text_color}; margin-top: 8px; font-style: italic;">
                "Smarter Packing. Shorter Routes. Faster Deliveries."
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

        # Module Navigation
        selected_module = st.radio(
            "PLATFORM MODULES",
            [
                "1. Overview Dashboard",
                "2. Parcel Management",
                "3. Sorting & Prioritization",
                "4. Package Optimization (Knapsack)",
                "5. Delivery Graph & Routing",
                "6. Performance Analytics",
                "7. Testing Centre",
                "8. Reports & Documentation"
            ],
            index=0
        )

        st.markdown("---")
        section_heading_color = "#94A3B8" if is_dark else "#334155"
        st.markdown(f"<p style='font-size: 0.8rem; font-weight: 700; color: {section_heading_color}; text-transform: uppercase;'>Dispatch Settings</p>", unsafe_allow_html=True)

        vehicle_capacity = st.slider(
            "Vehicle Capacity (kg)",
            min_value=10,
            max_value=250,
            value=capacity_default,
            step=5,
            help="Maximum payload capacity of delivery vehicle for this dispatch."
        )

        sort_criterion = st.selectbox(
            "Priority Sorting Key",
            options=["deadline", "priority", "priority_value"],
            format_func=lambda x: {
                "deadline": "Delivery Deadline (Earliest)",
                "priority": "Priority Rank (Critical First)",
                "priority_value": "Priority Value (Highest First)"
            }[x]
        )

        return_trip = st.checkbox("Return to Depot after delivery", value=True)

        st.markdown("---")
        card_bg = "#1E293B" if is_dark else "#F1F5F9"
        card_border = "#334155" if is_dark else "#CBD5E1"
        card_sub = "#94A3B8" if is_dark else "#475569"

        st.markdown(f"""
        <div style="background: {card_bg}; border: 1px solid {card_border}; border-radius: 8px; padding: 10px; font-size: 0.75rem; color: {card_sub};">
            <div style="color: #0284C7; font-weight: 700;">CAPSTONE SUBMISSION</div>
            <div>DAA 100-Marks Evaluation</div>
            <div style="margin-top: 4px; color: {card_sub};">4 Algorithms • Pure Manual Implementations</div>
        </div>
        """, unsafe_allow_html=True)

    return {
        "module": selected_module,
        "capacity": vehicle_capacity,
        "sort_criterion": sort_criterion,
        "return_trip": return_trip,
        "theme": theme_choice,
        "is_dark": is_dark
    }
