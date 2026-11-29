"""Unit tests for manual Merge Sort algorithm."""

import pytest
from algorithms.merge_sort import merge_sort, sort_parcels


def test_merge_sort_empty_and_single():
    assert merge_sort([]) == []
    single = [{"id": 1, "deadline_hours": 3.5}]
    assert merge_sort(single) == single


def test_merge_sort_deadline_ascending():
    parcels = [
        {"id": "P1", "deadline_hours": 5.0},
        {"id": "P2", "deadline_hours": 1.5},
        {"id": "P3", "deadline_hours": 8.0},
        {"id": "P4", "deadline_hours": 3.0},
    ]
    sorted_p = merge_sort(parcels, key="deadline_hours", reverse=False)
    deadlines = [p["deadline_hours"] for p in sorted_p]
    assert deadlines == [1.5, 3.0, 5.0, 8.0]


def test_merge_sort_priority_descending():
    parcels = [
        {"id": "P1", "priority": 2},
        {"id": "P2", "priority": 5},
        {"id": "P3", "priority": 1},
        {"id": "P4", "priority": 4},
    ]
    sorted_p = merge_sort(parcels, key="priority", reverse=True)
    priorities = [p["priority"] for p in sorted_p]
    assert priorities == [5, 4, 2, 1]


def test_merge_sort_stability():
    # If keys are equal, relative input order should be preserved
    parcels = [
        {"id": "A", "deadline_hours": 4.0},
        {"id": "B", "deadline_hours": 2.0},
        {"id": "C", "deadline_hours": 4.0},
        {"id": "D", "deadline_hours": 1.0},
    ]
    sorted_p = merge_sort(parcels, key="deadline_hours", reverse=False)
    ids = [p["id"] for p in sorted_p]
    assert ids == ["D", "B", "A", "C"]  # A came before C in input


def test_sort_parcels_criteria():
    parcels = [
        {"id": "P1", "weight_kg": 5, "value": 50, "deadline_hours": 3.0, "priority": 2},
        {"id": "P2", "weight_kg": 2, "value": 100, "deadline_hours": 6.0, "priority": 5},
    ]
    # By deadline: P1 first
    res_d, _ = sort_parcels(parcels, criterion="deadline")
    assert res_d[0]["id"] == "P1"

    # By priority: P2 first
    res_p, _ = sort_parcels(parcels, criterion="priority")
    assert res_p[0]["id"] == "P2"

    # By ratio (value / weight): P2 (100/2=50) vs P1 (50/5=10) -> P2 first
    res_r, _ = sort_parcels(parcels, criterion="ratio")
    assert res_r[0]["id"] == "P2"
