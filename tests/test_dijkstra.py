"""Unit tests for manual Dijkstra's algorithm and shortest paths."""

import pytest
from algorithms.dijkstra import dijkstra, reconstruct_path, compute_all_pairs_shortest_paths


@pytest.fixture
def sample_graph():
    return {
        "A": {"B": 4.0, "C": 2.0},
        "B": {"A": 4.0, "C": 1.0, "D": 5.0},
        "C": {"A": 2.0, "B": 1.0, "D": 8.0, "E": 10.0},
        "D": {"B": 5.0, "C": 8.0, "E": 2.0},
        "E": {"C": 10.0, "D": 2.0},
        "Isolated": {}
    }


def test_dijkstra_source_zero_distance(sample_graph):
    distances, _, _ = dijkstra(sample_graph, "A")
    assert distances["A"] == 0.0


def test_dijkstra_shortest_paths(sample_graph):
    distances, predecessors, _ = dijkstra(sample_graph, "A")
    # Path A -> C = 2
    assert distances["C"] == 2.0
    # Path A -> C -> B = 3 (better than direct A -> B which is 4)
    assert distances["B"] == 3.0
    # Path A -> C -> B -> D = 3 + 5 = 8
    assert distances["D"] == 8.0
    # Path A -> C -> B -> D -> E = 8 + 2 = 10 (better than direct A -> C -> E which is 12)
    assert distances["E"] == 10.0
    # Isolated node
    assert distances["Isolated"] == float("inf")


def test_reconstruct_path(sample_graph):
    _, predecessors, _ = dijkstra(sample_graph, "A")
    path_to_e = reconstruct_path(predecessors, "A", "E")
    assert path_to_e == ["A", "C", "B", "D", "E"]

    path_to_isolated = reconstruct_path(predecessors, "A", "Isolated")
    assert path_to_isolated == []


def test_compute_all_pairs(sample_graph):
    dist_matrix, path_matrix = compute_all_pairs_shortest_paths(sample_graph, ["A", "B", "E"])
    assert dist_matrix["A"]["E"] == 10.0
    assert dist_matrix["B"]["A"] == 3.0
    assert path_matrix["A"]["E"] == ["A", "C", "B", "D", "E"]
