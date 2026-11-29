"""
Nearest Neighbour TSP Approximation Implementation
Used to construct an efficient delivery tour visiting all selected parcel locations and returning to depot.

Theoretical Complexity:
- Time Complexity: O(K^2), where K is the number of delivery stops
- Space Complexity: O(K)
- Paradigm: Greedy Approximation Algorithm for NP-Hard Traveling Salesperson Problem
- Quality: Produces a valid Hamiltonian cycle in metric space within O(log K) factor of optimal
"""

from typing import List, Dict, Tuple, Any, Optional


def nearest_neighbour_tsp(
    depot_node: str,
    delivery_nodes: List[str],
    dist_matrix: Dict[str, Dict[str, float]],
    path_matrix: Optional[Dict[str, Dict[str, List[str]]]] = None
) -> Dict[str, Any]:
    """
    Builds a complete courier delivery tour starting from depot, visiting all delivery stops,
    and returning to depot using greedy nearest neighbour selection.
    
    Args:
        depot_node: Central warehouse / hub identifier (e.g., 'Hub_Central').
        delivery_nodes: List of unique customer delivery stop node IDs.
        dist_matrix: Pre-computed shortest path distances from Dijkstra.
        path_matrix: Optional pre-computed turn-by-turn road node sequences.
        
    Returns:
        Dictionary containing:
        - 'tour': Ordered sequence of stops [depot, stop_1, stop_2, ..., depot]
        - 'turn_by_turn': Detailed leg-by-leg breakdowns with distance and road path
        - 'total_distance': Total kilometers traveled
        - 'stats': Number of stops visited, greedy decisions made
    """
    # Remove duplicates and ensure depot is not in delivery set
    unique_stops = [node for node in set(delivery_nodes) if node != depot_node]

    # Handle trivial case: no stops
    if not unique_stops:
        return {
            "tour": [depot_node],
            "turn_by_turn": [],
            "total_distance": 0.0,
            "full_road_path": [depot_node],
            "stats": {"stops_count": 0, "legs_count": 0}
        }

    unvisited = set(unique_stops)
    current_node = depot_node
    tour = [depot_node]
    total_distance = 0.0
    turn_by_turn = []
    full_road_path = [depot_node]

    leg_number = 1

    # Greedily visit the nearest unvisited delivery location
    while unvisited:
        nearest_node = None
        min_dist = float("inf")

        for candidate in unvisited:
            d = dist_matrix.get(current_node, {}).get(candidate, float("inf"))
            if d < min_dist:
                min_dist = d
                nearest_node = candidate

        # If graph is disconnected and remaining nodes are unreachable
        if nearest_node is None or min_dist == float("inf"):
            # Break early with remaining nodes unreachable
            break

        # Record leg
        leg_info = {
            "leg": leg_number,
            "from": current_node,
            "to": nearest_node,
            "distance_km": round(min_dist, 2),
        }

        if path_matrix and current_node in path_matrix and nearest_node in path_matrix[current_node]:
            leg_road_nodes = path_matrix[current_node][nearest_node]
            leg_info["road_path"] = leg_road_nodes
            # Append intermediate road nodes excluding the starting one to prevent duplicate points
            if len(leg_road_nodes) > 1:
                full_road_path.extend(leg_road_nodes[1:])
        else:
            leg_info["road_path"] = [current_node, nearest_node]
            full_road_path.append(nearest_node)

        turn_by_turn.append(leg_info)
        total_distance += min_dist
        tour.append(nearest_node)
        unvisited.remove(nearest_node)
        current_node = nearest_node
        leg_number += 1

    # Return to depot leg
    return_dist = dist_matrix.get(current_node, {}).get(depot_node, float("inf"))
    if return_dist < float("inf"):
        return_leg = {
            "leg": leg_number,
            "from": current_node,
            "to": depot_node,
            "distance_km": round(return_dist, 2),
        }
        if path_matrix and current_node in path_matrix and depot_node in path_matrix[current_node]:
            leg_road_nodes = path_matrix[current_node][depot_node]
            return_leg["road_path"] = leg_road_nodes
            if len(leg_road_nodes) > 1:
                full_road_path.extend(leg_road_nodes[1:])
        else:
            return_leg["road_path"] = [current_node, depot_node]
            full_road_path.append(depot_node)

        turn_by_turn.append(return_leg)
        total_distance += return_dist
        tour.append(depot_node)

    return {
        "tour": tour,
        "turn_by_turn": turn_by_turn,
        "total_distance": round(total_distance, 2),
        "full_road_path": full_road_path,
        "unvisited_unreachable": list(unvisited),
        "stats": {
            "stops_count": len(unique_stops),
            "legs_count": len(turn_by_turn),
            "unreachable_count": len(unvisited)
        }
    }
