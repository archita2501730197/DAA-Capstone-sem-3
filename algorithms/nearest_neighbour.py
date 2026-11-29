"""
ROUTEX - Nearest Neighbour TSP Approximation Implementation
Used in Module 5 for generating vehicle delivery tours on Dijkstra's metric shortest-path closure.

Algorithmic Characteristics:
- Paradigm: Greedy Approximation Algorithm for NP-Hard Traveling Salesperson Problem
- Input: Warehouse (Depot) node, unique delivery location nodes, Dijkstra distance matrix
- Time Complexity: Theta(K^2), where K is number of delivery locations
- Space Complexity: O(K)
- Metric Guarantee: In metric graphs (satisfying triangle inequality via Dijkstra shortest paths),
  Nearest Neighbour produces a valid Hamiltonian tour within O(log K) of optimal.
- Deduplication: If multiple parcels are addressed to the same delivery node, that node is visited only once.
"""

from typing import List, Dict, Any, Optional


def nearest_neighbour_tsp(
    warehouse_node: str,
    delivery_nodes: List[str],
    dist_matrix: Dict[str, Dict[str, float]],
    path_matrix: Optional[Dict[str, Dict[str, List[str]]]] = None,
    return_to_warehouse: bool = True
) -> Dict[str, Any]:
    """
    Generates a delivery route visiting all delivery_nodes starting at warehouse_node.
    
    Args:
        warehouse_node: Central logistics depot identifier
        delivery_nodes: List of destination node identifiers (can contain duplicates)
        dist_matrix: Dijkstra shortest-path distance matrix
        path_matrix: Optional Dijkstra reconstructed turn-by-turn road node sequences
        return_to_warehouse: Whether the delivery vehicle must return to the warehouse depot
        
    Returns:
        Dictionary containing:
        - 'ordered_route': List of visited nodes [Warehouse, Stop 1, Stop 2, ..., Warehouse]
        - 'legs': Detailed leg-by-leg breakdowns with distance and road junction sequences
        - 'total_distance': Total route distance in kilometers
        - 'full_road_path': Complete connected sequence of physical road nodes
        - 'unreachable_nodes': Any nodes that could not be reached from the graph
        - 'stats': Number of stops, decisions, and efficiency metrics
    """
    # Deduplicate delivery stops and exclude warehouse from the unvisited customer set
    unique_stops = [node for node in dict.fromkeys(delivery_nodes) if node != warehouse_node]

    # Handle trivial case: no customer stops
    if not unique_stops:
        return {
            "ordered_route": [warehouse_node],
            "legs": [],
            "total_distance": 0.0,
            "full_road_path": [warehouse_node],
            "unreachable_nodes": [],
            "stats": {"stops_count": 0, "legs_count": 0, "return_trip": return_to_warehouse}
        }

    unvisited = set(unique_stops)
    current_node = warehouse_node
    ordered_route = [warehouse_node]
    total_distance = 0.0
    legs = []
    full_road_path = [warehouse_node]
    leg_idx = 1

    # Greedily pick nearest unvisited delivery location
    while unvisited:
        nearest_node = None
        min_dist = float("inf")

        for candidate in unvisited:
            dist = dist_matrix.get(current_node, {}).get(candidate, float("inf"))
            if dist < min_dist:
                min_dist = dist
                nearest_node = candidate

        # If disconnected graph prevents reaching remaining stops
        if nearest_node is None or min_dist == float("inf"):
            break

        # Reconstruct underlying physical road path between current_node and nearest_node
        road_nodes = [current_node, nearest_node]
        if path_matrix and current_node in path_matrix and nearest_node in path_matrix[current_node]:
            p = path_matrix[current_node][nearest_node]
            if p:
                road_nodes = p

        legs.append({
            "leg_number": leg_idx,
            "from_node": current_node,
            "to_node": nearest_node,
            "distance_km": round(min_dist, 2),
            "road_path": road_nodes
        })

        if len(road_nodes) > 1:
            full_road_path.extend(road_nodes[1:])
        else:
            full_road_path.append(nearest_node)

        total_distance += min_dist
        ordered_route.append(nearest_node)
        unvisited.remove(nearest_node)
        current_node = nearest_node
        leg_idx += 1

    # Optional return leg back to warehouse
    if return_to_warehouse and ordered_route[-1] != warehouse_node:
        return_dist = dist_matrix.get(current_node, {}).get(warehouse_node, float("inf"))
        if return_dist < float("inf"):
            road_nodes = [current_node, warehouse_node]
            if path_matrix and current_node in path_matrix and warehouse_node in path_matrix[current_node]:
                p = path_matrix[current_node][warehouse_node]
                if p:
                    road_nodes = p

            legs.append({
                "leg_number": leg_idx,
                "from_node": current_node,
                "to_node": warehouse_node,
                "distance_km": round(return_dist, 2),
                "road_path": road_nodes
            })
            if len(road_nodes) > 1:
                full_road_path.extend(road_nodes[1:])
            else:
                full_road_path.append(warehouse_node)

            total_distance += return_dist
            ordered_route.append(warehouse_node)

    return {
        "ordered_route": ordered_route,
        "legs": legs,
        "total_distance": round(total_distance, 2),
        "full_road_path": full_road_path,
        "unreachable_nodes": list(unvisited),
        "stats": {
            "stops_count": len(unique_stops),
            "legs_count": len(legs),
            "unreachable_count": len(unvisited),
            "return_trip": return_to_warehouse
        }
    }
