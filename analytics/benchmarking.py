"""
ROUTEX - Empirical Performance Benchmarking Engine (Module 6)
Measures actual execution times across varying dataset sizes (10, 100, 500, 1000, 2000+)
using high-precision time.perf_counter().
Strictly uses actual calculated runs (no hardcoded or fabricated data).
"""

import time
import random
import math
from typing import List, Dict, Any
from algorithms.merge_sort import merge_sort
from algorithms.knapsack import solve_knapsack_01
from algorithms.dijkstra import compute_all_pairs_matrix
from algorithms.nearest_neighbour import nearest_neighbour_tsp
from core.graph_manager import GraphManager


def generate_benchmark_parcels(count: int, seed: int = 42) -> List[Dict[str, Any]]:
    """Generates synthetic parcels for stress-testing without polluting primary inventory."""
    rng = random.Random(seed)
    node_pool = [
        "Zone_North", "Zone_South", "Zone_East", "Zone_West",
        "Zone_NorthEast", "Zone_NorthWest", "Zone_SouthEast", "Zone_SouthWest",
        "Zone_MidEast", "Zone_MidWest", "Zone_MidNorth", "Zone_MidSouth"
    ]
    parcels = []
    for i in range(1, count + 1):
        wt = rng.randint(1, 25)
        prio = rng.choice(["Critical", "High", "Medium", "Low"])
        val = rng.randint(20, 300)
        dl = round(rng.uniform(1.0, 14.0), 1)
        node = rng.choice(node_pool)
        parcels.append({
            "parcel_id": f"BENCH-{i:05d}",
            "customer_name": f"Tester {i}",
            "delivery_location": f"Zone {node}",
            "delivery_node": node,
            "weight": wt,
            "deadline": dl,
            "priority": prio,
            "priority_value": val
        })
    return parcels


def benchmark_merge_sort_sizes(sizes: List[int] = [10, 100, 500, 1000, 2500]) -> List[Dict[str, Any]]:
    """Benchmarks manual Merge Sort. Theoretical: O(N log N)."""
    results = []
    for n in sizes:
        parcels = generate_benchmark_parcels(n, seed=100)
        t0 = time.perf_counter()
        _ = merge_sort(parcels, key="deadline", reverse=False)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        n_log_n = n * math.log2(max(2, n))
        results.append({
            "size": n,
            "measured_time_ms": round(elapsed_ms, 4),
            "theoretical_curve": round(n_log_n, 1),
            "algorithm": "Merge Sort"
        })
    return results


def benchmark_knapsack_sizes(sizes: List[int] = [10, 50, 100, 250, 500], capacity: int = 100) -> List[Dict[str, Any]]:
    """Benchmarks manual 0/1 Knapsack DP. Theoretical: O(N * W)."""
    results = []
    for n in sizes:
        parcels = generate_benchmark_parcels(n, seed=200)
        t0 = time.perf_counter()
        res = solve_knapsack_01(parcels, capacity_kg=capacity)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        nw = n * capacity
        results.append({
            "size": n,
            "capacity": capacity,
            "measured_time_ms": round(elapsed_ms, 4),
            "theoretical_curve": nw,
            "cell_computations": res["stats"]["cells_computed"],
            "algorithm": "0/1 Knapsack DP"
        })
    return results


def benchmark_routing_sizes(stop_counts: List[int] = [3, 6, 9, 12, 16, 20]) -> List[Dict[str, Any]]:
    """Benchmarks Dijkstra All-Pairs and Nearest Neighbour TSP."""
    gm = GraphManager()
    graph = gm.adjacency
    warehouse = gm.warehouse
    nodes = list(gm.nodes.keys())
    candidates = [node for node in nodes if node != warehouse]

    results = []
    for k in stop_counts:
        # Loop over candidates if k exceeds candidate count
        selected = (candidates * ((k // len(candidates)) + 1))[:k]
        all_req = list(set([warehouse] + selected))

        # 1. Dijkstra
        t0 = time.perf_counter()
        dist_m, path_m = compute_all_pairs_matrix(graph, all_req)
        dijkstra_ms = (time.perf_counter() - t0) * 1000.0

        # 2. Nearest Neighbour TSP
        t1 = time.perf_counter()
        tsp_res = nearest_neighbour_tsp(warehouse, selected, dist_m, path_m, return_to_warehouse=True)
        tsp_ms = (time.perf_counter() - t1) * 1000.0

        results.append({
            "stops_k": k,
            "dijkstra_time_ms": round(dijkstra_ms, 4),
            "tsp_time_ms": round(tsp_ms, 4),
            "total_routing_ms": round(dijkstra_ms + tsp_ms, 4),
            "route_distance_km": tsp_res["total_distance"]
        })
    return results


def run_scalability_benchmarks() -> Dict[str, Any]:
    """Runs full automated benchmark across all 4 algorithms with real timers."""
    sort_data = benchmark_merge_sort_sizes([10, 100, 500, 1000, 2000])
    knap_data = benchmark_knapsack_sizes([10, 50, 100, 250, 500], capacity=100)
    route_data = benchmark_routing_sizes([3, 6, 9, 12, 16, 20])

    return {
        "merge_sort": sort_data,
        "knapsack": knap_data,
        "routing": route_data,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }
