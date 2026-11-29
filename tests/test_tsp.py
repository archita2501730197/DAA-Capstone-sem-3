"""Unit tests for manual Nearest Neighbour TSP approximation and pipeline integration."""

import pytest
from algorithms.tsp_nearest_neighbour import nearest_neighbour_tsp
from algorithms.benchmark import run_full_pipeline_benchmark
from data.generate_data import generate_parcels


def test_tsp_empty_stops():
    res = nearest_neighbour_tsp("Hub", [], {})
    assert res["tour"] == ["Hub"]
    assert res["total_distance"] == 0.0


def test_tsp_single_stop():
    dist_matrix = {
        "Hub": {"Zone1": 5.0},
        "Zone1": {"Hub": 5.0}
    }
    res = nearest_neighbour_tsp("Hub", ["Zone1"], dist_matrix)
    assert res["tour"] == ["Hub", "Zone1", "Hub"]
    assert res["total_distance"] == 10.0
    assert len(res["turn_by_turn"]) == 2


def test_tsp_multiple_stops_greedy_order():
    # Distance layout:
    # Hub -> A is 2, Hub -> B is 10
    # A -> B is 3, A -> Hub is 2
    # B -> Hub is 10, B -> A is 3
    dist_matrix = {
        "Hub": {"A": 2.0, "B": 10.0},
        "A": {"Hub": 2.0, "B": 3.0},
        "B": {"Hub": 10.0, "A": 3.0}
    }
    res = nearest_neighbour_tsp("Hub", ["A", "B"], dist_matrix)
    # Greedy choice from Hub should pick A (2 < 10)
    # Then from A to B (3)
    # Then return B to Hub (10)
    # Total distance = 2 + 3 + 10 = 15
    assert res["tour"] == ["Hub", "A", "B", "Hub"]
    assert res["total_distance"] == 15.0


def test_full_pipeline_integration():
    sample_parcels = generate_parcels(count=15, seed=77)
    res = run_full_pipeline_benchmark(sample_parcels, capacity_kg=40)

    # Check timings exist
    timings = res["timings_ms"]
    assert "merge_sort" in timings
    assert "knapsack_dp" in timings
    assert "dijkstra" in timings
    assert "tsp_nearest_neighbour" in timings
    assert timings["total_pipeline"] > 0

    # Check knapsack packing constraint
    knapsack = res["knapsack_result"]
    assert knapsack["total_weight"] <= 40

    # Check TSP tour
    tsp = res["tsp_result"]
    assert tsp["tour"][0] == "Hub_Central"
    if len(tsp["tour"]) > 1:
        assert tsp["tour"][-1] == "Hub_Central"
