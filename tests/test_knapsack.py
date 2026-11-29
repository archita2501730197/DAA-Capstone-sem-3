"""Unit tests for manual 0/1 Knapsack Dynamic Programming algorithm."""

import pytest
from algorithms.knapsack_dp import solve_knapsack_01


def test_knapsack_basic():
    # Classical knapsack problem:
    # Item 1: wt=2, val=12
    # Item 2: wt=1, val=10
    # Item 3: wt=3, val=20
    # Item 4: wt=2, val=15
    # Capacity = 5. Optimal: items 2 (1, 10), 4 (2, 15), 3 (3, 20) -> wt=6 (exceeds).
    # Correct optimal subsets:
    # {1, 2, 4} -> wt = 2+1+2 = 5, val = 12+10+15 = 37.
    # {2, 3} -> wt = 4, val = 30.
    # {3, 4} -> wt = 5, val = 35.
    # Max value is 37.
    parcels = [
        {"id": "P1", "weight_kg": 2, "value": 12},
        {"id": "P2", "weight_kg": 1, "value": 10},
        {"id": "P3", "weight_kg": 3, "value": 20},
        {"id": "P4", "weight_kg": 2, "value": 15},
    ]
    res = solve_knapsack_01(parcels, capacity_kg=5)
    assert res["total_value"] == 37.0
    assert res["total_weight"] <= 5.0
    selected_ids = {p["id"] for p in res["selected_parcels"]}
    assert selected_ids == {"P1", "P2", "P4"}
    assert len(res["rejected_parcels"]) == 1
    assert res["rejected_parcels"][0]["id"] == "P3"


def test_knapsack_zero_capacity():
    parcels = [{"id": "P1", "weight_kg": 5, "value": 100}]
    res = solve_knapsack_01(parcels, capacity_kg=0)
    assert res["total_value"] == 0.0
    assert len(res["selected_parcels"]) == 0
    assert len(res["rejected_parcels"]) == 1


def test_knapsack_overweight_items():
    parcels = [
        {"id": "P1", "weight_kg": 50, "value": 200},
        {"id": "P2", "weight_kg": 60, "value": 300},
    ]
    res = solve_knapsack_01(parcels, capacity_kg=30)
    assert res["total_value"] == 0.0
    assert len(res["selected_parcels"]) == 0


def test_knapsack_exact_fit():
    parcels = [
        {"id": "P1", "weight_kg": 10, "value": 50},
        {"id": "P2", "weight_kg": 15, "value": 70},
    ]
    res = solve_knapsack_01(parcels, capacity_kg=25)
    assert res["total_weight"] == 25.0
    assert res["total_value"] == 120.0
    assert len(res["selected_parcels"]) == 2
