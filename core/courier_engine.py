"""
ROUTEX - Central Courier Optimization Engine
Connects all 4 manual algorithmic modules into a seamless end-to-end execution pipeline.
Measures high-resolution execution times and prepares data structures for all UI modules and exports.
"""

import time
from typing import Dict, List, Any, Optional
from algorithms.merge_sort import sort_parcels_with_trace
from algorithms.knapsack import solve_knapsack_01
from algorithms.dijkstra import compute_all_pairs_matrix
from algorithms.nearest_neighbour import nearest_neighbour_tsp
from core.parcel_manager import ParcelManager
from core.graph_manager import GraphManager


class CourierOptimizationEngine:
    """Executes and records the complete 4-stage optimization pipeline."""

    def __init__(self, parcel_mgr: ParcelManager, graph_mgr: GraphManager):
        self.parcel_mgr = parcel_mgr
        self.graph_mgr = graph_mgr

    def run_pipeline(
        self,
        vehicle_capacity_kg: float = 50.0,
        sort_criterion: str = "deadline",
        return_to_warehouse: bool = True
    ) -> Dict[str, Any]:
        """
        Executes:
        1. Merge Sort package prioritization
        2. 0/1 Knapsack payload packing
        3. Dijkstra shortest paths on selected locations
        4. Nearest Neighbour TSP delivery routing
        
        Returns full execution metrics, DP tables, and turn-by-turn routes.
        """
        raw_parcels = self.parcel_mgr.get_all()
        graph = self.graph_mgr.adjacency
        warehouse = self.graph_mgr.warehouse

        # ---------------------------------------------------------
        # Step 1: Merge Sort Prioritization
        # ---------------------------------------------------------
        t0_sort = time.perf_counter()
        sorted_parcels, sort_stats, merge_stages = sort_parcels_with_trace(
            raw_parcels,
            sort_by=sort_criterion
        )
        sort_time_ms = (time.perf_counter() - t0_sort) * 1000.0

        # ---------------------------------------------------------
        # Step 2: 0/1 Knapsack Dynamic Programming
        # ---------------------------------------------------------
        t0_knap = time.perf_counter()
        knapsack_result = solve_knapsack_01(
            sorted_parcels,
            capacity_kg=vehicle_capacity_kg,
            weight_key="weight",
            value_key="priority_value"
        )
        knapsack_time_ms = (time.perf_counter() - t0_knap) * 1000.0

        selected_parcels = knapsack_result["selected_parcels"]
        rejected_parcels = knapsack_result["rejected_parcels"]

        # Distinct delivery nodes needed by selected parcels
        selected_nodes = list(dict.fromkeys([
            p["delivery_node"] for p in selected_parcels
            if p.get("delivery_node") in self.graph_mgr.nodes
        ]))

        # ---------------------------------------------------------
        # Step 3: Dijkstra All-Pairs Shortest Paths
        # ---------------------------------------------------------
        t0_dijkstra = time.perf_counter()
        required_nodes = list(set([warehouse] + selected_nodes))
        dist_matrix, path_matrix = compute_all_pairs_matrix(graph, required_nodes)
        dijkstra_time_ms = (time.perf_counter() - t0_dijkstra) * 1000.0

        # ---------------------------------------------------------
        # Step 4: Nearest Neighbour TSP Route Approximation
        # ---------------------------------------------------------
        t0_tsp = time.perf_counter()
        tsp_result = nearest_neighbour_tsp(
            warehouse_node=warehouse,
            delivery_nodes=selected_nodes,
            dist_matrix=dist_matrix,
            path_matrix=path_matrix,
            return_to_warehouse=return_to_warehouse
        )
        tsp_time_ms = (time.perf_counter() - t0_tsp) * 1000.0

        total_runtime_ms = sort_time_ms + knapsack_time_ms + dijkstra_time_ms + tsp_time_ms

        return {
            "vehicle_capacity": vehicle_capacity_kg,
            "sort_criterion": sort_criterion,
            "raw_parcels": raw_parcels,
            "sorted_parcels": sorted_parcels,
            "sort_stats": sort_stats,
            "merge_stages": merge_stages,
            "knapsack_result": knapsack_result,
            "selected_parcels": selected_parcels,
            "rejected_parcels": rejected_parcels,
            "selected_nodes": selected_nodes,
            "dist_matrix": dist_matrix,
            "path_matrix": path_matrix,
            "tsp_result": tsp_result,
            "timings_ms": {
                "merge_sort": round(sort_time_ms, 4),
                "knapsack_dp": round(knapsack_time_ms, 4),
                "dijkstra": round(dijkstra_time_ms, 4),
                "tsp_nearest_neighbour": round(tsp_time_ms, 4),
                "total_pipeline": round(total_runtime_ms, 4)
            },
            "summary": {
                "total_incoming": len(raw_parcels),
                "high_priority_count": sum(1 for p in raw_parcels if p.get("priority") in ["Critical", "High"]),
                "selected_count": len(selected_parcels),
                "rejected_count": len(rejected_parcels),
                "total_weight_loaded": knapsack_result["total_weight"],
                "remaining_capacity": knapsack_result["remaining_capacity"],
                "total_priority_value": knapsack_result["total_value"],
                "delivery_locations_count": len(selected_nodes),
                "total_route_distance_km": tsp_result["total_distance"],
                "total_runtime_ms": round(total_runtime_ms, 3)
            }
        }
