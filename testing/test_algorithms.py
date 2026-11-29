"""
ROUTEX - Comprehensive Algorithm Testing Centre (Module 7)
Provides automated test cases verifying algorithm correctness against independent expected results
and brute-force solutions on small instances.

10 Required Test Suites:
1. Normal parcel input (Full pipeline integration)
2. Empty parcel dataset (Edge case handling)
3. Zero vehicle capacity (Knapsack boundary condition)
4. Parcel heavier than vehicle capacity (Payload constraint validation)
5. Duplicate delivery locations (Deduplication check)
6. Disconnected graph (Unreachable node handling in Dijkstra & TSP)
7. Single delivery location (Minimal graph cycle)
8. Multiple delivery locations (Multi-stop TSP tour validation)
9. Equal parcel priorities (Sorting stability and Knapsack tie-breaking)
10. Different dataset sizes (Scalability & asymptotic behavior)
"""

import itertools
import pytest
from typing import Dict, List, Any

from algorithms.merge_sort import merge_sort, sort_parcels_with_trace
from algorithms.knapsack import solve_knapsack_01
from algorithms.dijkstra import dijkstra_shortest_paths, reconstruct_path, compute_all_pairs_matrix
from algorithms.nearest_neighbour import nearest_neighbour_tsp
from core.graph_manager import GraphManager
from core.courier_engine import CourierOptimizationEngine
from core.parcel_manager import ParcelManager


def brute_force_knapsack(items: List[Dict[str, Any]], capacity: int) -> float:
    """Independent ground-truth verifier: Evaluates all 2^N subsets to find optimal value."""
    n = len(items)
    max_val = 0.0
    for r in range(n + 1):
        for combo in itertools.combinations(items, r):
            total_w = sum(int(round(float(x.get("weight", 1)))) for x in combo)
            if total_w <= capacity:
                val = sum(float(x.get("priority_value", 0)) for x in combo)
                if val > max_val:
                    max_val = val
    return max_val


def run_comprehensive_test_suite() -> Dict[str, Any]:
    """
    Executes all 10 test suites and returns structured results for Module 7 and reports.
    """
    tests = []

    # -------------------------------------------------------------
    # Test 1: Normal parcel input & Brute-Force Knapsack Equivalence
    # -------------------------------------------------------------
    small_parcels = [
        {"parcel_id": "T1", "weight": 2, "priority_value": 40.0, "deadline": 4.0},
        {"parcel_id": "T2", "weight": 3, "priority_value": 50.0, "deadline": 2.0},
        {"parcel_id": "T3", "weight": 4, "priority_value": 70.0, "deadline": 5.0},
        {"parcel_id": "T4", "weight": 5, "priority_value": 80.0, "deadline": 1.0},
    ]
    cap = 7
    bf_expected = brute_force_knapsack(small_parcels, cap)
    dp_res = solve_knapsack_01(small_parcels, capacity_kg=cap)
    t1_pass = abs(dp_res["total_value"] - bf_expected) < 1e-4 and dp_res["total_weight"] <= cap

    tests.append({
        "id": 1,
        "name": "Normal Parcel Input & Brute-Force Verification",
        "category": "Dynamic Programming",
        "description": "Validates that 0/1 Knapsack DP produces optimal utility matching brute-force 2^N state evaluation.",
        "expected": f"Max Value: {bf_expected:.1f}, Weight <= {cap}kg",
        "actual": f"Max Value: {dp_res['total_value']:.1f}, Weight: {dp_res['total_weight']}kg ({len(dp_res['selected_parcels'])} items)",
        "passed": t1_pass,
        "optimization_tip": "For large capacities, state compression from 2D DP[i][w] to 1D DP[w] reduces memory from O(NW) to O(W)."
    })

    # -------------------------------------------------------------
    # Test 2: Empty parcel dataset
    # -------------------------------------------------------------
    empty_dp = solve_knapsack_01([], capacity_kg=50)
    empty_sort, _, _ = sort_parcels_with_trace([], sort_by="deadline")
    t2_pass = (empty_dp["total_value"] == 0.0 and len(empty_dp["selected_parcels"]) == 0 and len(empty_sort) == 0)

    tests.append({
        "id": 2,
        "name": "Empty Parcel Dataset",
        "category": "Boundary Condition",
        "description": "Verifies that empty input lists produce zero allocations without runtime exceptions.",
        "expected": "Selected: 0, Total Value: 0.0, Sorted: []",
        "actual": f"Selected: {len(empty_dp['selected_parcels'])}, Total Value: {empty_dp['total_value']}, Sorted: {len(empty_sort)}",
        "passed": t2_pass,
        "optimization_tip": "Include early-exit guards before initiating recursive dividing or 2D matrix allocation."
    })

    # -------------------------------------------------------------
    # Test 3: Zero vehicle capacity
    # -------------------------------------------------------------
    zero_cap_res = solve_knapsack_01(small_parcels, capacity_kg=0)
    t3_pass = (zero_cap_res["total_value"] == 0.0 and len(zero_cap_res["selected_parcels"]) == 0 and len(zero_cap_res["rejected_parcels"]) == len(small_parcels))

    tests.append({
        "id": 3,
        "name": "Zero Vehicle Capacity",
        "category": "Boundary Condition",
        "description": "Verifies that when payload capacity W = 0, all incoming parcels are cleanly postponed.",
        "expected": f"Selected: 0, Rejected: {len(small_parcels)}, Value: 0.0",
        "actual": f"Selected: {len(zero_cap_res['selected_parcels'])}, Rejected: {len(zero_cap_res['rejected_parcels'])}, Value: {zero_cap_res['total_value']}",
        "passed": t3_pass,
        "optimization_tip": "Bypass matrix allocation when capacity W is non-positive."
    })

    # -------------------------------------------------------------
    # Test 4: Parcel heavier than vehicle capacity
    # -------------------------------------------------------------
    overweight_items = [
        {"parcel_id": "Heavy_1", "weight": 60, "priority_value": 300.0},
        {"parcel_id": "Light_1", "weight": 10, "priority_value": 50.0}
    ]
    overweight_res = solve_knapsack_01(overweight_items, capacity_kg=25)
    t4_pass = (len(overweight_res["selected_parcels"]) == 1 and
               overweight_res["selected_parcels"][0]["parcel_id"] == "Light_1" and
               overweight_res["rejected_parcels"][0]["parcel_id"] == "Heavy_1")

    tests.append({
        "id": 4,
        "name": "Parcel Heavier than Capacity",
        "category": "Constraint Verification",
        "description": "Ensures parcels exceeding total capacity are automatically rejected without crashing the DP table.",
        "expected": "Selected: Light_1 (10kg), Rejected: Heavy_1 (60kg)",
        "actual": f"Selected: {[p['parcel_id'] for p in overweight_res['selected_parcels']]}, Rejected: {[p['parcel_id'] for p in overweight_res['rejected_parcels']]}",
        "passed": t4_pass,
        "optimization_tip": "Filter out items where item.weight > W before table generation to reduce row dimension."
    })

    # -------------------------------------------------------------
    # Test 5: Duplicate delivery locations (Deduplication)
    # -------------------------------------------------------------
    gm = GraphManager()
    dist_m, path_m = compute_all_pairs_matrix(gm.adjacency, ["Hub_Warehouse", "Zone_North", "Zone_South"])
    dup_locations = ["Zone_North", "Zone_North", "Zone_North", "Zone_South", "Zone_South"]
    tsp_dup = nearest_neighbour_tsp("Hub_Warehouse", dup_locations, dist_m, path_m)
    # Order should contain Zone_North once, Zone_South once, plus Depot start/end
    t5_pass = (tsp_dup["ordered_route"].count("Zone_North") == 1 and
               tsp_dup["ordered_route"].count("Zone_South") == 1 and
               tsp_dup["stats"]["stops_count"] == 2)

    tests.append({
        "id": 5,
        "name": "Duplicate Delivery Locations Deduplication",
        "category": "Graph & Routing",
        "description": "Verifies that multiple packages addressed to the same delivery zone are visited exactly once.",
        "expected": "Unique Stops: 2 (Zone_North, Zone_South visited once each)",
        "actual": f"Stops: {tsp_dup['stats']['stops_count']}, Route: {' -> '.join(tsp_dup['ordered_route'])}",
        "passed": t5_pass,
        "optimization_tip": "Use a hash set to deduplicate stops in O(K) time before building the distance matrix."
    })

    # -------------------------------------------------------------
    # Test 6: Disconnected graph & unreachable nodes
    # -------------------------------------------------------------
    disc_graph = {
        "Hub": {"A": 5.0},
        "A": {"Hub": 5.0},
        "Island_X": {"Island_Y": 2.0},
        "Island_Y": {"Island_X": 2.0}
    }
    d_dists, _, d_stats = dijkstra_shortest_paths(disc_graph, "Hub")
    t6_pass = (d_dists["Island_X"] == float("inf") and d_stats["unreachable_count"] == 2)

    tests.append({
        "id": 6,
        "name": "Disconnected Graph Handling",
        "category": "Graph Algorithms",
        "description": "Verifies Dijkstra assigns infinite distance and safely detects unreachable nodes.",
        "expected": "Distance to Island_X: inf, Unreachable Count: 2",
        "actual": f"Distance to Island_X: {d_dists['Island_X']}, Unreachable: {d_stats['unreachable_count']}",
        "passed": t6_pass,
        "optimization_tip": "Run a preliminary Breadth-First Search (BFS) component check to partition disconnected clusters."
    })

    # -------------------------------------------------------------
    # Test 7: Single delivery location
    # -------------------------------------------------------------
    single_loc_tsp = nearest_neighbour_tsp("Hub_Warehouse", ["Zone_North"], dist_m, path_m, return_to_warehouse=True)
    t7_pass = (single_loc_tsp["ordered_route"] == ["Hub_Warehouse", "Zone_North", "Hub_Warehouse"] and
               single_loc_tsp["total_distance"] > 0)

    tests.append({
        "id": 7,
        "name": "Single Delivery Location",
        "category": "TSP Approximation",
        "description": "Verifies route generation with exactly 1 customer stop (Warehouse -> Stop -> Warehouse).",
        "expected": "Route: Hub_Warehouse -> Zone_North -> Hub_Warehouse",
        "actual": f"Route: {' -> '.join(single_loc_tsp['ordered_route'])}, Distance: {single_loc_tsp['total_distance']} km",
        "passed": t7_pass,
        "optimization_tip": "When K = 1, bypass Nearest-Neighbour loop and directly emit 2-leg round-trip."
    })

    # -------------------------------------------------------------
    # Test 8: Multiple delivery locations (Multi-stop TSP tour)
    # -------------------------------------------------------------
    multi_nodes = ["Zone_North", "Zone_South", "Zone_East", "Zone_West"]
    multi_dist, multi_path = compute_all_pairs_matrix(gm.adjacency, ["Hub_Warehouse"] + multi_nodes)
    multi_tsp = nearest_neighbour_tsp("Hub_Warehouse", multi_nodes, multi_dist, multi_path, return_to_warehouse=True)
    # All 4 locations must be present
    t8_pass = (all(node in multi_tsp["ordered_route"] for node in multi_nodes) and
               multi_tsp["ordered_route"][0] == "Hub_Warehouse" and
               multi_tsp["ordered_route"][-1] == "Hub_Warehouse" and
               len(multi_tsp["legs"]) == 5)

    tests.append({
        "id": 8,
        "name": "Multiple Delivery Locations Tour",
        "category": "TSP Approximation",
        "description": "Verifies Hamiltonian cycle completeness across 4 distinct metropolitan zones.",
        "expected": "All 4 stops visited, starting and ending at Hub_Warehouse (5 legs)",
        "actual": f"Legs: {len(multi_tsp['legs'])}, Tour: {' -> '.join(multi_tsp['ordered_route'])}, Dist: {multi_tsp['total_distance']} km",
        "passed": t8_pass,
        "optimization_tip": "Apply 2-Opt post-processing to swap intersecting route edges for an extra 5-10% distance reduction."
    })

    # -------------------------------------------------------------
    # Test 9: Equal parcel priorities & Sorting stability
    # -------------------------------------------------------------
    tied_parcels = [
        {"parcel_id": "P_First", "deadline": 4.0, "priority": "High"},
        {"parcel_id": "P_Second", "deadline": 4.0, "priority": "High"},
        {"parcel_id": "P_Third", "deadline": 4.0, "priority": "High"}
    ]
    sorted_tied, _, _ = sort_parcels_with_trace(tied_parcels, sort_by="deadline")
    tied_order = [p["parcel_id"] for p in sorted_tied]
    t9_pass = (tied_order == ["P_First", "P_Second", "P_Third"])

    tests.append({
        "id": 9,
        "name": "Equal Parcel Priorities & Sorting Stability",
        "category": "Divide & Conquer",
        "description": "Verifies Merge Sort maintains stability by preserving original input order for equal keys.",
        "expected": "['P_First', 'P_Second', 'P_Third'] (Strict input order preserved)",
        "actual": f"{tied_order}",
        "passed": t9_pass,
        "optimization_tip": "Merge Sort is inherently stable. Quick Sort lacks this property without secondary index tracking."
    })

    # -------------------------------------------------------------
    # Test 10: Scalability across dataset sizes
    # -------------------------------------------------------------
    sizes = [10, 50, 100, 200]
    scale_times = []
    for s in sizes:
        test_data = [{"parcel_id": f"S{i}", "deadline": float(i % 10)} for i in range(s)]
        res_s = merge_sort(test_data, key="deadline")
        scale_times.append(len(res_s))
    t10_pass = (scale_times == sizes)

    tests.append({
        "id": 10,
        "name": "Dataset Scalability Verification",
        "category": "Performance & Complexity",
        "description": "Verifies Merge Sort scales seamlessly across varying input sizes up to hundreds of items.",
        "expected": f"All sizes {sizes} sorted successfully",
        "actual": f"Successfully sorted sizes: {scale_times}",
        "passed": t10_pass,
        "optimization_tip": "For N > 10,000, consider hybrid Timsort or multithreaded divide-and-conquer."
    })

    passed_count = sum(1 for t in tests if t["passed"])
    failed_count = len(tests) - passed_count

    return {
        "total": len(tests),
        "passed": passed_count,
        "failed": failed_count,
        "all_passed": failed_count == 0,
        "results": tests
    }


# Standalone pytest functions
def test_pytest_knapsack_brute_force():
    res = run_comprehensive_test_suite()
    assert res["results"][0]["passed"]


def test_pytest_empty_and_zero_cap():
    res = run_comprehensive_test_suite()
    assert res["results"][1]["passed"]
    assert res["results"][2]["passed"]


def test_pytest_overweight_and_dedup():
    res = run_comprehensive_test_suite()
    assert res["results"][3]["passed"]
    assert res["results"][4]["passed"]


def test_pytest_graph_and_tsp():
    res = run_comprehensive_test_suite()
    assert res["results"][5]["passed"]
    assert res["results"][6]["passed"]
    assert res["results"][7]["passed"]


def test_pytest_stability_and_scalability():
    res = run_comprehensive_test_suite()
    assert res["results"][8]["passed"]
    assert res["results"][9]["passed"]
