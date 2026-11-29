"""
ROUTEX - Performance Charts & Visualizations
Builds interactive Plotly visualizations and Matplotlib academic performance figures.
"""

import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
import io
import pandas as pd
from typing import Dict, List, Any


def build_scalability_plotly_figure(bench_data: Dict[str, Any], is_dark: bool = False) -> Any:
    """Builds interactive Plotly comparison curves for Merge Sort, Knapsack, and Routing."""
    sort_df = pd.DataFrame(bench_data["merge_sort"])
    knap_df = pd.DataFrame(bench_data["knapsack"])
    route_df = pd.DataFrame(bench_data["routing"])

    chart_theme = "plotly_dark" if is_dark else "plotly_white"
    bg_color = "#131B2E" if is_dark else "#FFFFFF"
    text_color = "#F8FAFC" if is_dark else "#0F172A"

    # Merge Sort Figure
    fig_sort = go.Figure()
    fig_sort.add_trace(go.Scatter(
        x=sort_df["size"],
        y=sort_df["measured_time_ms"],
        mode="lines+markers",
        name="Measured Runtime (ms)",
        line=dict(color="#38BDF8" if is_dark else "#2563EB", width=3),
        marker=dict(size=8, color="#60A5FA" if is_dark else "#1D4ED8")
    ))
    fig_sort.update_layout(
        title="Merge Sort Scalability: O(N log N)",
        xaxis_title="Input Size (N Parcels)",
        yaxis_title="Execution Time (ms)",
        template=chart_theme,
        height=320,
        margin=dict(l=20, r=20, t=40, b=20),
        paper_bgcolor=bg_color,
        plot_bgcolor=bg_color,
        font=dict(color=text_color)
    )

    # Knapsack Figure
    fig_knap = go.Figure()
    fig_knap.add_trace(go.Scatter(
        x=knap_df["size"],
        y=knap_df["measured_time_ms"],
        mode="lines+markers",
        name="Measured Runtime (ms)",
        line=dict(color="#10B981", width=3),
        marker=dict(size=8, color="#059669")
    ))
    fig_knap.update_layout(
        title="0/1 Knapsack DP Scalability: O(N * W)",
        xaxis_title="Number of Parcels (N)",
        yaxis_title="Execution Time (ms)",
        template=chart_theme,
        height=320,
        margin=dict(l=20, r=20, t=40, b=20),
        paper_bgcolor=bg_color,
        plot_bgcolor=bg_color,
        font=dict(color=text_color)
    )

    # Routing Figure
    fig_route = go.Figure()
    fig_route.add_trace(go.Scatter(
        x=route_df["stops_k"],
        y=route_df["dijkstra_time_ms"],
        mode="lines+markers",
        name="Dijkstra All-Pairs",
        line=dict(color="#F59E0B", width=2.5)
    ))
    fig_route.add_trace(go.Scatter(
        x=route_df["stops_k"],
        y=route_df["tsp_time_ms"],
        mode="lines+markers",
        name="Nearest Neighbour TSP",
        line=dict(color="#EC4899", width=2.5)
    ))
    fig_route.add_trace(go.Scatter(
        x=route_df["stops_k"],
        y=route_df["total_routing_ms"],
        mode="lines+markers",
        name="Combined Routing",
        line=dict(color="#818CF8" if is_dark else "#6366F1", width=3, dash="dot")
    ))
    fig_route.update_layout(
        title="Routing Algorithms Scalability: Dijkstra + Nearest Neighbour",
        xaxis_title="Delivery Stops Count (K)",
        yaxis_title="Execution Time (ms)",
        template=chart_theme,
        height=320,
        margin=dict(l=20, r=20, t=40, b=20),
        paper_bgcolor=bg_color,
        plot_bgcolor=bg_color,
        font=dict(color=text_color)
    )

    return fig_sort, fig_knap, fig_route


def build_runtime_share_donut(timings: Dict[str, float], is_dark: bool = False) -> go.Figure:
    """Builds an enterprise donut chart for the active pipeline execution time share."""
    labels = [
        "Merge Sort Prioritization",
        "0/1 Knapsack DP Packing",
        "Dijkstra Shortest Paths",
        "Nearest Neighbour TSP Tour"
    ]
    values = [
        timings.get("merge_sort", 0.001),
        timings.get("knapsack_dp", 0.001),
        timings.get("dijkstra", 0.001),
        timings.get("tsp_nearest_neighbour", 0.001)
    ]
    colors = ["#38BDF8", "#10B981", "#F59E0B", "#A855F7"] if is_dark else ["#2563EB", "#10B981", "#F59E0B", "#8B5CF6"]
    bg_color = "#131B2E" if is_dark else "#FFFFFF"
    text_color = "#F8FAFC" if is_dark else "#0F172A"

    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.55,
        marker=dict(colors=colors),
        textinfo="percent+label",
        hoverinfo="label+value+percent"
    )])
    fig.update_layout(
        title="Pipeline Execution Time Share",
        showlegend=False,
        height=280,
        margin=dict(l=10, r=10, t=35, b=10),
        paper_bgcolor=bg_color,
        font=dict(color=text_color)
    )
    return fig


def build_matplotlib_comparison_figure(bench_data: Dict[str, Any]) -> io.BytesIO:
    """
    Builds a high-resolution multi-panel Matplotlib figure for paper report embedding.
    Returns PNG bytes in an io.BytesIO buffer.
    """
    sort_df = pd.DataFrame(bench_data["merge_sort"])
    knap_df = pd.DataFrame(bench_data["knapsack"])
    route_df = pd.DataFrame(bench_data["routing"])

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(14, 4), dpi=150)
    fig.suptitle("ROUTEX - Algorithmic Scalability & Complexity Verification", fontsize=14, fontweight="bold", y=1.02)

    # 1. Merge Sort
    ax1.plot(sort_df["size"], sort_df["measured_time_ms"], marker="o", color="#2563EB", linewidth=2, label="Measured (ms)")
    ax1.set_title("Merge Sort: O(N log N)", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Input Size N")
    ax1.set_ylabel("Time (ms)")
    ax1.grid(True, linestyle="--", alpha=0.6)
    ax1.legend(loc="upper left")

    # 2. Knapsack DP
    ax2.plot(knap_df["size"], knap_df["measured_time_ms"], marker="s", color="#10B981", linewidth=2, label="Measured (ms)")
    ax2.set_title("0/1 Knapsack DP: O(N * W)", fontsize=11, fontweight="bold")
    ax2.set_xlabel("Number of Items N")
    ax2.set_ylabel("Time (ms)")
    ax2.grid(True, linestyle="--", alpha=0.6)
    ax2.legend(loc="upper left")

    # 3. Routing
    ax3.plot(route_df["stops_k"], route_df["dijkstra_time_ms"], marker="^", color="#F59E0B", linewidth=1.8, label="Dijkstra")
    ax3.plot(route_df["stops_k"], route_df["tsp_time_ms"], marker="d", color="#EC4899", linewidth=1.8, label="NN TSP")
    ax3.set_title("Routing Scalability", fontsize=11, fontweight="bold")
    ax3.set_xlabel("Delivery Stops K")
    ax3.set_ylabel("Time (ms)")
    ax3.grid(True, linestyle="--", alpha=0.6)
    ax3.legend(loc="upper left")

    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf
