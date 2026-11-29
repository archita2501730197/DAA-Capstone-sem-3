"""
ROUTEX - Delivery Graph & Road Network Manager (Module 5)
Provides city graph modeling, vertex management, edge distance customization,
and NetworkX conversion for visualization (algorithms remain strictly manual).
"""

import json
from typing import Dict, List, Tuple, Any, Optional
import networkx as nx


DEFAULT_METRO_NODES: Dict[str, Dict[str, Any]] = {
    "Hub_Warehouse": {"name": "Central Logistics Hub (Warehouse Depot)", "x": 50, "y": 50, "type": "depot", "color": "#EF4444"},
    "Zone_North": {"name": "North Business District", "x": 50, "y": 88, "type": "commercial", "color": "#3B82F6"},
    "Zone_South": {"name": "South Tech Park", "x": 50, "y": 12, "type": "commercial", "color": "#3B82F6"},
    "Zone_East": {"name": "East Residential Heights", "x": 88, "y": 50, "type": "residential", "color": "#10B981"},
    "Zone_West": {"name": "West Harbor Docks", "x": 12, "y": 50, "type": "industrial", "color": "#F59E0B"},
    "Zone_NorthEast": {"name": "North-East University Campus", "x": 78, "y": 80, "type": "education", "color": "#8B5CF6"},
    "Zone_NorthWest": {"name": "North-West Suburbs", "x": 22, "y": 80, "type": "residential", "color": "#10B981"},
    "Zone_SouthEast": {"name": "South-East Medical Center", "x": 78, "y": 20, "type": "healthcare", "color": "#EC4899"},
    "Zone_SouthWest": {"name": "South-West Airport Cargo", "x": 22, "y": 20, "type": "logistics", "color": "#F59E0B"},
    "Zone_MidEast": {"name": "Mid-East Commercial Plaza", "x": 68, "y": 54, "type": "commercial", "color": "#3B82F6"},
    "Zone_MidWest": {"name": "Mid-West Downtown", "x": 32, "y": 46, "type": "commercial", "color": "#3B82F6"},
    "Zone_MidNorth": {"name": "Mid-North Transit Hub", "x": 48, "y": 70, "type": "transit", "color": "#06B6D4"},
    "Zone_MidSouth": {"name": "Mid-South Industrial Zone", "x": 52, "y": 30, "type": "industrial", "color": "#F59E0B"},
}

DEFAULT_METRO_EDGES: List[Tuple[str, str, float]] = [
    # Spokes from Warehouse Depot
    ("Hub_Warehouse", "Zone_MidNorth", 4.2),
    ("Hub_Warehouse", "Zone_MidSouth", 4.5),
    ("Hub_Warehouse", "Zone_MidEast", 3.8),
    ("Hub_Warehouse", "Zone_MidWest", 3.5),

    # Mid Connectors
    ("Zone_MidNorth", "Zone_North", 4.8),
    ("Zone_MidNorth", "Zone_NorthEast", 6.1),
    ("Zone_MidNorth", "Zone_NorthWest", 5.9),
    ("Zone_MidSouth", "Zone_South", 4.6),
    ("Zone_MidSouth", "Zone_SouthEast", 5.8),
    ("Zone_MidSouth", "Zone_SouthWest", 6.2),
    ("Zone_MidEast", "Zone_East", 5.0),
    ("Zone_MidEast", "Zone_NorthEast", 6.5),
    ("Zone_MidEast", "Zone_SouthEast", 6.8),
    ("Zone_MidWest", "Zone_West", 5.2),
    ("Zone_MidWest", "Zone_NorthWest", 6.4),
    ("Zone_MidWest", "Zone_SouthWest", 6.0),

    # Outer Arterial Ring Roads
    ("Zone_NorthWest", "Zone_North", 6.2),
    ("Zone_North", "Zone_NorthEast", 6.0),
    ("Zone_NorthEast", "Zone_East", 7.1),
    ("Zone_East", "Zone_SouthEast", 6.9),
    ("Zone_SouthEast", "Zone_South", 6.3),
    ("Zone_South", "Zone_SouthWest", 6.7),
    ("Zone_SouthWest", "Zone_West", 7.0),
    ("Zone_West", "Zone_NorthWest", 6.8),
]


class GraphManager:
    """Manages the delivery graph, edge weights, node creation, and visualization helpers."""

    def __init__(
        self,
        nodes: Optional[Dict[str, Dict[str, Any]]] = None,
        edges: Optional[List[Tuple[str, str, float]]] = None,
        warehouse: str = "Hub_Warehouse"
    ):
        self._nodes = {k: dict(v) for k, v in (nodes or DEFAULT_METRO_NODES).items()}
        self._edges = [tuple(e) for e in (edges or DEFAULT_METRO_EDGES)]
        self._warehouse = warehouse
        self._rebuild_adjacency()

    def _rebuild_adjacency(self):
        """Constructs bidirectional adjacency list from edges list."""
        self._adjacency: Dict[str, Dict[str, float]] = {node: {} for node in self._nodes}
        for u, v, w in self._edges:
            if u not in self._adjacency:
                self._adjacency[u] = {}
            if v not in self._adjacency:
                self._adjacency[v] = {}
            w_float = round(float(w), 2)
            self._adjacency[u][v] = w_float
            self._adjacency[v][u] = w_float

    @property
    def warehouse(self) -> str:
        return self._warehouse

    @property
    def nodes(self) -> Dict[str, Dict[str, Any]]:
        return {k: dict(v) for k, v in self._nodes.items()}

    @property
    def edges(self) -> List[Tuple[str, str, float]]:
        return list(self._edges)

    @property
    def adjacency(self) -> Dict[str, Dict[str, float]]:
        return {u: dict(neighbors) for u, neighbors in self._adjacency.items()}

    def add_location(
        self,
        node_id: str,
        name: str,
        x: float,
        y: float,
        loc_type: str = "residential",
        connected_to: Optional[str] = None,
        distance_km: float = 5.0
    ) -> Tuple[bool, str]:
        """Adds a new delivery location node to the graph and connects it."""
        node_key = str(node_id).strip()
        if not node_key:
            return False, "Node ID cannot be empty."
        if node_key in self._nodes:
            return False, f"Location '{node_key}' already exists."

        self._nodes[node_key] = {
            "name": name,
            "x": float(x),
            "y": float(y),
            "type": loc_type,
            "color": "#6366F1"
        }

        if connected_to and connected_to in self._nodes:
            self._edges.append((node_key, connected_to, round(float(distance_km), 2)))

        self._rebuild_adjacency()
        return True, f"Location {node_key} added successfully."

    def update_road_distance(self, u: str, v: str, new_distance_km: float) -> Tuple[bool, str]:
        """Modifies road distance or connects two nodes."""
        if u not in self._nodes or v not in self._nodes:
            return False, f"Nodes '{u}' or '{v}' do not exist."
        if u == v:
            return False, "Self-loop edge distances are not allowed."
        if new_distance_km <= 0:
            return False, "Road distance must be greater than 0 km."

        dist_val = round(float(new_distance_km), 2)
        # Update existing edge if present
        updated = False
        new_edge_list = []
        for e1, e2, w in self._edges:
            if (e1 == u and e2 == v) or (e1 == v and e2 == u):
                new_edge_list.append((u, v, dist_val))
                updated = True
            else:
                new_edge_list.append((e1, e2, w))

        if not updated:
            new_edge_list.append((u, v, dist_val))

        self._edges = new_edge_list
        self._rebuild_adjacency()
        return True, f"Distance between {u} and {v} updated to {dist_val} km."

    def to_networkx(self) -> nx.Graph:
        """
        Creates a NetworkX Graph representation purely for visualization and layout.
        NOTE: Graph algorithms (Dijkstra, TSP) are performed strictly via our manual implementations.
        """
        G = nx.Graph()
        for node_id, data in self._nodes.items():
            G.add_node(node_id, **data)
        for u, v, w in self._edges:
            G.add_edge(u, v, weight=w)
        return G
