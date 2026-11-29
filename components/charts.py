"""
ROUTEX - Chart Rendering Helpers (Plotly & Graph Visualizations)
Used in Module 1 (Overview) and Module 5 (Routing Map).
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from typing import Dict, List, Any


def render_overview_charts(
    raw_parcels: List[Dict[str, Any]],
    selected_parcels: List[Dict[str, Any]],
    rejected_parcels: List[Dict[str, Any]],
    timings: Dict[str, float],
    is_dark: bool = False
):
    """Generates the four analytical charts for Module 1 with theme-adaptive colors."""
    df_raw = pd.DataFrame(raw_parcels)

    chart_theme = "plotly_dark" if is_dark else "plotly_white"
    bg_color = "#131B2E" if is_dark else "#FFFFFF"
    text_color = "#F8FAFC" if is_dark else "#0F172A"

    # 1. Priority Distribution
    prio_counts = df_raw["priority"].value_counts().reset_index()
    prio_counts.columns = ["Priority", "Count"]
    color_map = {
        "Critical": "#EF4444",
        "High": "#F97316",
        "Medium": "#3B82F6",
        "Low": "#94A3B8"
    }
    fig_prio = px.bar(
        prio_counts,
        x="Priority",
        y="Count",
        color="Priority",
        color_discrete_map=color_map,
        title="Incoming Parcel Priority Distribution",
        text="Count"
    )
    fig_prio.update_layout(
        template=chart_theme,
        height=260,
        margin=dict(l=15, r=15, t=35, b=15),
        showlegend=False,
        paper_bgcolor=bg_color,
        plot_bgcolor=bg_color,
        font=dict(color=text_color)
    )

    # 2. Parcel Weight Distribution
    fig_weight = px.histogram(
        df_raw,
        x="weight",
        nbins=10,
        color_discrete_sequence=["#38BDF8" if is_dark else "#2563EB"],
        title="Package Weight Distribution (kg)",
        labels={"weight": "Weight (kg)"}
    )
    fig_weight.update_layout(
        template=chart_theme,
        height=260,
        margin=dict(l=15, r=15, t=35, b=15),
        bargap=0.1,
        paper_bgcolor=bg_color,
        plot_bgcolor=bg_color,
        font=dict(color=text_color)
    )

    # 3. Delivery Status (Selected vs Postponed)
    status_df = pd.DataFrame([
        {"Status": "Loaded in Vehicle", "Count": len(selected_parcels)},
        {"Status": "Postponed / Capacity Gate", "Count": len(rejected_parcels)}
    ])
    fig_status = px.pie(
        status_df,
        names="Status",
        values="Count",
        title="0/1 Knapsack Packing Allocation",
        color="Status",
        color_discrete_map={"Loaded in Vehicle": "#10B981", "Postponed / Capacity Gate": "#F59E0B"},
        hole=0.45
    )
    fig_status.update_layout(
        template=chart_theme,
        height=260,
        margin=dict(l=15, r=15, t=35, b=15),
        paper_bgcolor=bg_color,
        font=dict(color=text_color)
    )

    # 4. Algorithm Runtime
    time_df = pd.DataFrame([
        {"Algorithm": "Merge Sort", "Time_ms": timings.get("merge_sort", 0.0)},
        {"Algorithm": "Knapsack DP", "Time_ms": timings.get("knapsack_dp", 0.0)},
        {"Algorithm": "Dijkstra", "Time_ms": timings.get("dijkstra", 0.0)},
        {"Algorithm": "Nearest Neighbour", "Time_ms": timings.get("tsp_nearest_neighbour", 0.0)}
    ])
    fig_runtime = px.bar(
        time_df,
        x="Algorithm",
        y="Time_ms",
        color="Algorithm",
        color_discrete_sequence=["#38BDF8", "#10B981", "#F59E0B", "#A855F7"] if is_dark else ["#2563EB", "#10B981", "#F59E0B", "#8B5CF6"],
        title="Algorithm Execution Time (ms)",
        text="Time_ms"
    )
    fig_runtime.update_traces(texttemplate='%{text:.3f} ms', textposition='outside')
    fig_runtime.update_layout(
        template=chart_theme,
        height=260,
        margin=dict(l=15, r=15, t=35, b=15),
        showlegend=False,
        paper_bgcolor=bg_color,
        plot_bgcolor=bg_color,
        font=dict(color=text_color)
    )

    return fig_prio, fig_weight, fig_status, fig_runtime


def render_route_map_plotly(
    nodes_meta: Dict[str, Dict[str, Any]],
    edges: List[Any],
    warehouse_id: str,
    tour_nodes: List[str],
    selected_stops: List[str],
    is_dark: bool = False
) -> go.Figure:
    """Builds interactive delivery road network with theme-adaptive contrast."""
    fig = go.Figure()

    chart_theme = "plotly_dark" if is_dark else "plotly_white"
    bg_color = "#131B2E" if is_dark else "#FFFFFF"
    plot_bg = "#0F172A" if is_dark else "#F8FAFC"
    text_color = "#F8FAFC" if is_dark else "#0F172A"
    edge_color = "#475569" if is_dark else "#CBD5E1"
    tour_color = "#38BDF8" if is_dark else "#2563EB"
    tour_marker = "#60A5FA" if is_dark else "#1E40AF"

    # 1. Base Road Network Edges
    for u, v, w in edges:
        if u in nodes_meta and v in nodes_meta:
            x0, y0 = nodes_meta[u]["x"], nodes_meta[u]["y"]
            x1, y1 = nodes_meta[v]["x"], nodes_meta[v]["y"]
            fig.add_trace(go.Scatter(
                x=[x0, x1, None],
                y=[y0, y1, None],
                mode="lines",
                line=dict(color=edge_color, width=2),
                hoverinfo="text",
                hovertext=f"Road: {u} ↔ {v} ({w} km)",
                showlegend=False
            ))

    # 2. TSP Delivery Route Trajectory
    tour_x, tour_y = [], []
    for nid in tour_nodes:
        if nid in nodes_meta:
            tour_x.append(nodes_meta[nid]["x"])
            tour_y.append(nodes_meta[nid]["y"])

    if len(tour_x) > 1:
        fig.add_trace(go.Scatter(
            x=tour_x,
            y=tour_y,
            mode="lines+markers",
            line=dict(color=tour_color, width=4),
            marker=dict(size=7, color=tour_marker),
            name="TSP Delivery Route",
            hoverinfo="skip"
        ))

    # 3. All City Nodes
    all_x = [d["x"] for d in nodes_meta.values()]
    all_y = [d["y"] for d in nodes_meta.values()]
    all_labels = [f"<b>{k}</b><br>{d['name']}<br>Type: {d.get('type', 'Zone')}" for k, d in nodes_meta.items()]

    fig.add_trace(go.Scatter(
        x=all_x,
        y=all_y,
        mode="markers+text",
        marker=dict(size=15, color="#64748B" if is_dark else "#94A3B8"),
        text=[k.replace("Zone_", "") for k in nodes_meta.keys()],
        textposition="top center",
        hoverinfo="text",
        hovertext=all_labels,
        name="Road Network Nodes"
    ))

    # 4. Highlight Active Delivery Stops
    active_stops = [s for s in selected_stops if s in nodes_meta and s != warehouse_id]
    if active_stops:
        fig.add_trace(go.Scatter(
            x=[nodes_meta[s]["x"] for s in active_stops],
            y=[nodes_meta[s]["y"] for s in active_stops],
            mode="markers",
            marker=dict(size=19, color="#10B981", symbol="circle", line=dict(color="white", width=2)),
            name="Selected Delivery Stops",
            hoverinfo="text",
            hovertext=[f"Delivery Stop: {nodes_meta[s]['name']}" for s in active_stops]
        ))

    # 5. Warehouse / Depot Node
    if warehouse_id in nodes_meta:
        fig.add_trace(go.Scatter(
            x=[nodes_meta[warehouse_id]["x"]],
            y=[nodes_meta[warehouse_id]["y"]],
            mode="markers+text",
            marker=dict(size=24, color="#EF4444", symbol="star", line=dict(color="white", width=2)),
            text=["WAREHOUSE DEPOT"],
            textposition="bottom center",
            name="Logistics Warehouse (Start/End)",
            hoverinfo="text",
            hovertext=[nodes_meta[warehouse_id]["name"]]
        ))

    fig.update_layout(
        template=chart_theme,
        height=540,
        margin=dict(l=10, r=10, t=30, b=10),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        plot_bgcolor=plot_bg,
        paper_bgcolor=bg_color,
        font=dict(color=text_color)
    )
    return fig
