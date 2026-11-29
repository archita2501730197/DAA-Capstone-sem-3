"""
ROUTEX - Dijkstra's Algorithm Implementation (Greedy Graph Paradigm)
Used in Module 5 for calculating physical road shortest paths between delivery nodes.

Algorithmic Characteristics:
- Paradigm: Greedy Graph Shortest Path
- Data Structures: Min-Heap Priority Queue, Adjacency List
- Invariant: Once a vertex is settled/extracted from heap, its shortest distance is finalized
- Time Complexity:
  * Using binary heap: O((V + E) log V)
- Space Complexity: O(V + E) for adjacency list, distances, and predecessors
- Handles:
  * Disconnected graphs / unreachable nodes (sets distance to infinity)
  * Multi-hop routes and arbitrary positive edge weights
"""

import heapq
from typing import Dict, List, Tuple, Any, Optional


def dijkstra_shortest_paths(
    graph: Dict[str, Dict[str, float]],
    source: str
) -> Tuple[Dict[str, float], Dict[str, Optional[str]], Dict[str, Any]]:
    """
    Computes shortest distances and predecessors from source to all vertices.
    
    Args:
        graph: Adjacency list: {node: {neighbor: weight, ...}}
        source: Source node key
        
    Returns:
        (distances_dict, predecessors_dict, execution_stats)
    """
    distances = {node: float("inf") for node in graph}
    predecessors = {node: None for node in graph}
    stats = {"relaxations": 0, "heap_pops": 0, "nodes_visited": 0, "unreachable_count": 0}

    if source not in graph:
        return distances, predecessors, stats

    distances[source] = 0.0
    priority_queue = [(0.0, source)]
    visited = set()

    while priority_queue:
        current_distance, current_node = heapq.heappop(priority_queue)
        stats["heap_pops"] += 1

        if current_node in visited:
            continue
        visited.add(current_node)
        stats["nodes_visited"] += 1

        for neighbor, edge_weight in graph.get(current_node, {}).items():
            if neighbor in visited:
                continue

            new_distance = current_distance + edge_weight

            # Greedy relaxation step
            if new_distance < distances.get(neighbor, float("inf")):
                distances[neighbor] = round(new_distance, 4)
                predecessors[neighbor] = current_node
                heapq.heappush(priority_queue, (new_distance, neighbor))
                stats["relaxations"] += 1

    stats["unreachable_count"] = sum(1 for d in distances.values() if d == float("inf"))
    return distances, predecessors, stats


def reconstruct_path(
    predecessors: Dict[str, Optional[str]],
    source: str,
    target: str
) -> List[str]:
    """
    Reconstructs the node-by-node sequence from source to target.
    Returns empty list if target is unreachable.
    """
    if source == target:
        return [source]

    path = []
    curr = target
    while curr is not None:
        path.append(curr)
        if curr == source:
            break
        curr = predecessors.get(curr)

    if not path or path[-1] != source:
        return []

    path.reverse()
    return path


def compute_all_pairs_matrix(
    graph: Dict[str, Dict[str, float]],
    required_nodes: List[str]
) -> Tuple[Dict[str, Dict[str, float]], Dict[str, Dict[str, List[str]]]]:
    """
    Calculates shortest distances and actual path sequences between all pairs
    in required_nodes by running Dijkstra rooted at each node.
    
    Returns:
        (distance_matrix, path_sequence_matrix)
    """
    unique_nodes = list(dict.fromkeys(required_nodes))
    dist_matrix: Dict[str, Dict[str, float]] = {}
    path_matrix: Dict[str, Dict[str, List[str]]] = {}

    for u in unique_nodes:
        dist_matrix[u] = {}
        path_matrix[u] = {}
        if u not in graph:
            for v in unique_nodes:
                dist_matrix[u][v] = 0.0 if u == v else float("inf")
                path_matrix[u][v] = [u] if u == v else []
            continue

        dists_u, preds_u, _ = dijkstra_shortest_paths(graph, u)

        for v in unique_nodes:
            d = dists_u.get(v, float("inf"))
            dist_matrix[u][v] = d
            if d < float("inf"):
                path_matrix[u][v] = reconstruct_path(preds_u, u, v)
            else:
                path_matrix[u][v] = []

    return dist_matrix, path_matrix


# Backward compatibility aliases
dijkstra = dijkstra_shortest_paths
compute_all_pairs_shortest_paths = compute_all_pairs_matrix
