"""
0/1 Knapsack Dynamic Programming Implementation
Used for optimal package selection (box filling) under vehicle weight capacity constraints.

Theoretical Complexity:
- Time Complexity: O(N * W), where N is number of parcels and W is vehicle weight capacity.
- Space Complexity: O(N * W) for the 2D tabulation table.
- Paradigm: Dynamic Programming (Bottom-Up Tabulation with Backtracking).
"""

from typing import List, Dict, Any, Tuple


def solve_knapsack_01(
    parcels: List[Dict[str, Any]],
    capacity_kg: int,
    value_key: str = "value",
    weight_key: str = "weight_kg"
) -> Dict[str, Any]:
    """
    Selects the optimal subset of parcels to maximize total value without exceeding capacity.
    
    Args:
        parcels: List of parcel dictionaries.
        capacity_kg: Vehicle payload capacity in integer kilograms.
        value_key: Key representing utility/importance (e.g. 'value', 'priority').
        weight_key: Key representing item weight in kg.
        
    Returns:
        Dictionary containing:
        - 'selected_parcels': List of chosen parcels
        - 'rejected_parcels': List of unselected parcels
        - 'total_weight': Combined weight of selected parcels
        - 'total_value': Optimal maximized utility
        - 'dp_table': 2D list of shape (N+1) x (W+1)
        - 'stats': Cell operations, table dimension details
    """
    n = len(parcels)
    W = int(capacity_kg)

    # Weights must be positive integers for exact discrete DP indexing
    # We round weights to nearest integer (at least 1 kg)
    weights = [max(1, int(round(p.get(weight_key, 1)))) for p in parcels]
    values = [float(p.get(value_key, 1.0)) for p in parcels]

    # Initialize (N + 1) x (W + 1) DP table with zeros
    # dp[i][w] stores maximum value achievable using a subset of items 0..i-1 with weight <= w
    dp = [[0.0 for _ in range(W + 1)] for _ in range(n + 1)]

    cell_computations = 0

    # Build DP table bottom-up
    for i in range(1, n + 1):
        wt_i = weights[i - 1]
        val_i = values[i - 1]

        for w in range(W + 1):
            cell_computations += 1
            if wt_i > w:
                # Case 1: Item is too heavy to fit into current sub-capacity w
                dp[i][w] = dp[i - 1][w]
            else:
                # Case 2: Maximize between excluding the item or including it
                exclude_val = dp[i - 1][w]
                include_val = dp[i - 1][w - wt_i] + val_i
                dp[i][w] = max(exclude_val, include_val)

    # Optimal maximum value obtained
    max_value = dp[n][W]

    # Backtracking to identify which parcels were selected
    selected_indices = []
    curr_w = W
    for i in range(n, 0, -1):
        # If the value changed from dp[i-1][curr_w], item i-1 was included
        # Use a small epsilon for floating point comparison safety
        if abs(dp[i][curr_w] - dp[i - 1][curr_w]) > 1e-6:
            selected_indices.append(i - 1)
            curr_w -= weights[i - 1]

    # Reverse to restore natural sequential order
    selected_indices.reverse()

    selected_set = set(selected_indices)
    selected_parcels = [parcels[idx] for idx in selected_indices]
    rejected_parcels = [parcels[idx] for idx in range(n) if idx not in selected_set]

    total_weight = sum(p.get(weight_key, 0) for p in selected_parcels)

    return {
        "selected_parcels": selected_parcels,
        "rejected_parcels": rejected_parcels,
        "total_weight": round(total_weight, 2),
        "total_value": round(max_value, 2),
        "capacity": W,
        "dp_table": dp,
        "stats": {
            "n_items": n,
            "capacity": W,
            "table_cells": (n + 1) * (W + 1),
            "cell_computations": cell_computations,
            "selected_count": len(selected_parcels),
            "rejected_count": len(rejected_parcels),
        }
    }
