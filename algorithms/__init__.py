"""
ROUTEX - Core Algorithms Package
Pure first-principles algorithmic implementations for DAA Capstone evaluation:
- Divide & Conquer: Merge Sort with intermediate merge stage tracing
- Dynamic Programming: 0/1 Knapsack with 2D tabulation and backtracking
- Greedy Graph: Dijkstra's Shortest Path with priority queue
- Approximation: Nearest Neighbour TSP on Dijkstra metric closure
"""

from .merge_sort import merge_sort, sort_parcels_with_trace
from .knapsack import solve_knapsack_01
from .dijkstra import dijkstra_shortest_paths, reconstruct_path, compute_all_pairs_matrix
from .nearest_neighbour import nearest_neighbour_tsp

__all__ = [
    "merge_sort",
    "sort_parcels_with_trace",
    "solve_knapsack_01",
    "dijkstra_shortest_paths",
    "reconstruct_path",
    "compute_all_pairs_matrix",
    "nearest_neighbour_tsp",
]
