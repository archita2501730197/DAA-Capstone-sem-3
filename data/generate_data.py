"""
City Road Network & Parcel Dataset Generator
Creates realistic courier logistics data:
- Road network with vertices (coordinates, depot, delivery zones), intersections, and road distances.
- Parcels with weights, priority scores, market value, deadlines, and destination nodes.
"""

import json
import csv
import random
from typing import Dict, List, Any


# Standard City Network Blueprint (Metropolitan Courier Hub & 12 Zones)
DEFAULT_NODES = {
    "Hub_Central": {"name": "Central Logistics Hub (Depot)", "x": 50, "y": 50, "type": "depot"},
    "Zone_North": {"name": "North Business District", "x": 50, "y": 85, "type": "commercial"},
    "Zone_South": {"name": "South Tech Park", "x": 50, "y": 15, "type": "commercial"},
    "Zone_East": {"name": "East Residential Heights", "x": 85, "y": 50, "type": "residential"},
    "Zone_West": {"name": "West Harbor & Docks", "x": 15, "y": 50, "type": "industrial"},
    "Zone_NorthEast": {"name": "North-East University Campus", "x": 75, "y": 80, "type": "education"},
    "Zone_NorthWest": {"name": "North-West Suburbs", "x": 25, "y": 80, "type": "residential"},
    "Zone_SouthEast": {"name": "South-East Medical Center", "x": 75, "y": 20, "type": "healthcare"},
    "Zone_SouthWest": {"name": "South-West Airport Cargo", "x": 25, "y": 20, "type": "logistics"},
    "Zone_MidEast": {"name": "Mid-East Commercial Plaza", "x": 65, "y": 55, "type": "commercial"},
    "Zone_MidWest": {"name": "Mid-West Downtown", "x": 35, "y": 45, "type": "commercial"},
    "Zone_MidNorth": {"name": "Mid-North Transit Station", "x": 48, "y": 68, "type": "transit"},
    "Zone_MidSouth": {"name": "Mid-South Industrial Estate", "x": 52, "y": 32, "type": "industrial"},
}

# Undirected road segments connecting zones with road distances (in km)
DEFAULT_EDGES = [
    # Spokes from Central Hub
    ("Hub_Central", "Zone_MidNorth", 4.2),
    ("Hub_Central", "Zone_MidSouth", 4.5),
    ("Hub_Central", "Zone_MidEast", 3.8),
    ("Hub_Central", "Zone_MidWest", 3.5),

    # Mid Ring Connections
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

    # Outer Perimeter Arterial Roads
    ("Zone_NorthWest", "Zone_North", 6.2),
    ("Zone_North", "Zone_NorthEast", 6.0),
    ("Zone_NorthEast", "Zone_East", 7.1),
    ("Zone_East", "Zone_SouthEast", 6.9),
    ("Zone_SouthEast", "Zone_South", 6.3),
    ("Zone_South", "Zone_SouthWest", 6.7),
    ("Zone_SouthWest", "Zone_West", 7.0),
    ("Zone_West", "Zone_NorthWest", 6.8),
]


def build_graph_adjacency_list(edges: List[tuple]) -> Dict[str, Dict[str, float]]:
    """Constructs bidirectional adjacency list from edge list."""
    graph = {}
    for u, v, w in edges:
        if u not in graph:
            graph[u] = {}
        if v not in graph:
            graph[v] = {}
        graph[u][v] = round(float(w), 2)
        graph[v][u] = round(float(w), 2)
    return graph


def get_city_network() -> Dict[str, Any]:
    """Returns nodes metadata and adjacency representation of the city."""
    adjacency = build_graph_adjacency_list(DEFAULT_EDGES)
    return {
        "depot": "Hub_Central",
        "nodes": DEFAULT_NODES,
        "edges": DEFAULT_EDGES,
        "adjacency": adjacency
    }


def generate_parcels(
    count: int = 25,
    seed: int = 42,
    destination_pool: List[str] = None
) -> List[Dict[str, Any]]:
    """
    Generates synthetic parcel records with realistic attributes.
    
    Attributes:
    - parcel_id: Unique tracking code (e.g., 'PKG-1001')
    - customer_name: Recipient name
    - destination: Delivery node key
    - weight_kg: Integer weight (1kg to 25kg)
    - value: Monetary / importance utility (10 to 300)
    - priority: Scale 1 (standard) to 5 (critical / emergency)
    - deadline_hours: Time limit in hours (1.0 to 12.0)
    - fragile: Boolean flag
    """
    random.seed(seed)

    if destination_pool is None:
        destination_pool = [k for k in DEFAULT_NODES if k != "Hub_Central"]

    first_names = ["Aarav", "Priya", "Rahul", "Ananya", "Rohan", "Sneha", "Vikram", "Isha", "Aditya", "Neha", "Karan", "Meera", "Arjun", "Pooja", "Kabir", "Tanvi"]
    last_names = ["Sharma", "Verma", "Patel", "Singh", "Gupta", "Deshmukh", "Nair", "Reddy", "Mehta", "Iyer", "Chopra", "Joshi"]
    items = ["Medical Supplies", "Urgent Legal Documents", "Laptop & Electronics", "Specialty Food Pack", "Automotive Parts", "Apparel & Shoes", "Textbooks", "Precision Tools", "Laboratory Samples", "Smart Home Device"]

    parcels = []
    for i in range(1, count + 1):
        cust = f"{random.choice(first_names)} {random.choice(last_names)}"
        dest = random.choice(destination_pool)
        weight = random.randint(1, 20)  # Integer kg for knapsack compatibility
        base_priority = random.choice([1, 2, 2, 3, 3, 4, 5])
        
        # Deadlines correlated with priority (higher priority = earlier deadline)
        if base_priority == 5:
            deadline = round(random.uniform(1.0, 3.0), 1)
            val = random.randint(120, 300)
        elif base_priority == 4:
            deadline = round(random.uniform(2.5, 5.0), 1)
            val = random.randint(90, 220)
        elif base_priority == 3:
            deadline = round(random.uniform(4.0, 8.0), 1)
            val = random.randint(60, 160)
        else:
            deadline = round(random.uniform(6.0, 14.0), 1)
            val = random.randint(20, 100)

        parcels.append({
            "parcel_id": f"PKG-{1000 + i}",
            "customer_name": cust,
            "destination": dest,
            "destination_name": DEFAULT_NODES[dest]["name"],
            "item_description": random.choice(items),
            "weight_kg": weight,
            "value": val,
            "priority": base_priority,
            "deadline_hours": deadline,
            "fragile": random.choice([True, False, False])
        })

    return parcels


def save_default_data():
    """Generates and writes standard sample files to disk."""
    city_data = get_city_network()
    with open("data/city_graph.json", "w") as f:
        json.dump(city_data, f, indent=2)

    # Standard 25 parcels
    std_parcels = generate_parcels(25, seed=42)
    with open("data/sample_parcels.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(std_parcels[0].keys()))
        writer.writeheader()
        writer.writerows(std_parcels)

    # Large 100 parcels for stress testing
    large_parcels = generate_parcels(100, seed=123)
    with open("data/sample_large_parcels.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(large_parcels[0].keys()))
        writer.writeheader()
        writer.writerows(large_parcels)


if __name__ == "__main__":
    save_default_data()
    print("Default datasets generated successfully in data/")
