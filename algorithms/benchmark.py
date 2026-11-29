"""
Benchmarking and Empirical Performance Profiler
Used for Phase 4: Performance Testing & Optimization.
Measures execution time across various dataset sizes, analyzes theoretical Big-O vs empirical times,
and generates performance data for visual charts.
"""

import time
import random
from typing import List, Dict, Any
from algorithms.merge_sort import merge_sort, sort_parcels
from algorithms.knapsack_dp import solve_knapsack_01
from algorithms.dijkstra import dijkstra, compute_all_pairs_shortest_paths
from algorithms.tsp_nearest_neighbour import nearest_neighbour_tsp
from data.generate_data import get_city_network, generate_parcels, build_graph_adjacency_list


def measure_execution_time(func, *args, **kwargs) -> tuple:
    """
    Executes a function and measures its elapsed time using high-resolution time.perf_counter().
    
    Returns:
        (result, elapsed_time_ms)
    """
    start = time.perf_counter()
    result = func(*args, **kwargs)
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return result, elapsed_ms


def benchmark_merge_sort(sizes: List[int] = [10, 50, 100, 250, 500, 1000, 2000], trials: int = 3) -> List[Dict[str, Any]]:
    """
    Profiles manual Merge Sort over increasing input sizes.
    Theoretical complexity: O(N log N)
    """
    results = []
    for n in sizes:
        total_time = 0.0
        total_comps = 0
        total_splits = 0

        for seed_offset in range(trials):
            parcels = generate_parcels(count=n, seed=100 + seed_offset)
            stats = {"comparisons": 0, "splits": 0}
            start = time.perf_counter()
            _ = merge_sort(parcels, key="deadline_hours", reverse=False, stats=stats)
            elapsed_ms = (time.perf_counter() - start) * 1000.0

            total_time += elapsed_ms
            total_comps += stats["comparisons"]
            total_splits += stats["splits"]

        avg_ms = total_time / trials
        results.append({
            "size": n,
            "avg_time_ms": round(avg_ms, 4),
            "comparisons": total_comps // trials,
            "splits": total_splits // trials,
            "theoretical_n_log_n": round(n * (len(bin(n)) - 2), 2)
        })
    return results


def benchmark_knapsack(sizes: List[int] = [10, 25, 50, 100, 200], capacity: int = 100, trials: int = 3) -> List[Dict[str, Any]]:
    """
    Profiles manual 0/1 Knapsack DP over increasing parcel counts at fixed capacity W.
    Theoretical complexity: O(N * W)
    """
    results = []
    for n in sizes:
        total_time = 0.0
        total_cells = 0

        for seed_offset in range(trials):
            parcels = generate_parcels(count=n, seed=200 + seed_offset)
            start = time.perf_counter()
            res = solve_knapsack_01(parcels, capacity_kg=capacity)
            elapsed_ms = (time.perf_counter() - start) * 1000.0

            total_time += elapsed_ms
            total_cells += res["stats"]["cell_computations"]

        avg_ms = total_time / trials
        results.append({
            "n_parcels": n,
            "capacity": capacity,
            "avg_time_ms": round(avg_ms, 4),
            "cell_computations": total_cells // trials,
            "theoretical_nw": n * capacity
        })
    return results


def benchmark_dijkstra_and_tsp(stop_counts: List[int] = [3, 5, 8, 12, 16, 20], trials: int = 3) -> List[Dict[str, Any]]:
    """
    Profiles Dijkstra all-pairs calculation and Nearest-Neighbor TSP approximation.
    Theoretical complexity:
    - Dijkstra: O(K * (V + E) log V)
    - Nearest Neighbour TSP: O(K^2)
    """
    city = get_city_network()
    graph = city["adjacency"]
    depot = city["depot"]
    nodes_pool = [k for k in city["nodes"] if k != depot]

    results = []
    for k in stop_counts:
        # If requested stops exceed pool, repeat/synthesize nodes for testing
        test_stops = (nodes_pool * ((k // len(nodes_pool)) + 1))[:k]

        total_dijkstra_ms = 0.0
        total_tsp_ms = 0.0
        total_dist = 0.0

        for _ in range(trials):
            # 1. Dijkstra All-Pairs
            t0 = time.perf_counter()
            dist_matrix, path_matrix = compute_all_pairs_shortest_paths(graph, [depot] + test_stops)
            dijkstra_ms = (time.perf_counter() - t0) * 1000.0

            # 2. Nearest Neighbour TSP
            t1 = time.perf_counter()
            tsp_res = nearest_neighbour_tsp(depot, test_stops, dist_matrix, path_matrix)
            tsp_ms = (time.perf_counter() - t1) * 1000.0

            total_dijkstra_ms += dijkstra_ms
            total_tsp_ms += tsp_ms
            total_dist += tsp_res["total_distance"]

        results.append({
            "stops_k": k,
            "dijkstra_time_ms": round(total_dijkstra_ms / trials, 4),
            "tsp_time_ms": round(total_tsp_ms / trials, 4),
            "total_route_time_ms": round((total_dijkstra_ms + total_tsp_ms) / trials, 4),
            "avg_tour_distance_km": round(total_dist / trials, 2)
        })
    return results


def run_full_pipeline_benchmark(parcels: List[Dict[str, Any]], capacity_kg: int = 50) -> Dict[str, Any]:
    """
    Runs the complete integrated 4-algorithm pipeline on a given parcel dataset and returns
    detailed execution timings and solution artifacts.
    """
    city = get_city_network()
    graph = city["adjacency"]
    depot = city["depot"]

    # Step 1: Merge Sort Prioritization
    start = time.perf_counter()
    sorted_parcels, sort_stats = sort_parcels(parcels, criterion="deadline")
    sort_time_ms = (time.perf_counter() - start) * 1000.0

    # Step 2: 0/1 Knapsack DP Selection
    start = time.perf_counter()
    knapsack_result = solve_knapsack_01(sorted_parcels, capacity_kg=capacity_kg)
    knapsack_time_ms = (time.perf_counter() - start) * 1000.0

    selected = knapsack_result["selected_parcels"]
    delivery_stops = list({p["destination"] for p in selected})

    # Step 3: Dijkstra Shortest Paths
    start = time.perf_counter()
    relevant_nodes = list(set([depot] + delivery_stops))
    dist_matrix, path_matrix = compute_all_pairs_shortest_paths(graph, relevant_nodes)
    dijkstra_time_ms = (time.perf_counter() - start) * 1000.0

    # Step 4: Nearest Neighbour TSP Route Approximation
    start = time.perf_counter()
    tsp_result = nearest_neighbour_tsp(depot, delivery_stops, dist_matrix, path_matrix)
    tsp_time_ms = (time.perf_counter() - start) * 1000.0

    total_pipeline_time_ms = sort_time_ms + knapsack_time_ms + dijkstra_time_ms + tsp_time_ms

    return {
        "timings_ms": {
            "merge_sort": round(sort_time_ms, 3),
            "knapsack_dp": round(knapsack_time_ms, 3),
            "dijkstra": round(dijkstra_time_ms, 3),
            "tsp_nearest_neighbour": round(tsp_time_ms, 3),
            "total_pipeline": round(total_pipeline_time_ms, 3),
        },
        "sort_stats": sort_stats,
        "sorted_parcels": sorted_parcels,
        "knapsack_result": knapsack_result,
        "dijkstra_matrix": dist_matrix,
        "tsp_result": tsp_result,
        "city_graph": city
    }
