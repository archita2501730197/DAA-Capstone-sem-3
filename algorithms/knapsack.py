"""
ROUTEX - 0/1 Knapsack Dynamic Programming Implementation
Used in Module 4 for vehicle box filling and payload optimization under capacity constraints.

Algorithmic Characteristics:
- Paradigm: Dynamic Programming (Bottom-Up Tabulation with Backtracking)
- State Definition: DP[i][w] = Maximum priority value achievable using a subset of first i parcels with weight <= w
- Recurrence Relation:
    DP[i][w] = DP[i-1][w]                                      if weight[i-1] > w
    DP[i][w] = max(DP[i-1][w], DP[i-1][w - weight[i-1]] + val[i-1])  if weight[i-1] <= w
- Base Case: DP[0][w] = 0 for all w, DP[i][0] = 0 for all i
- Time Complexity:  Theta(n * W)
- Space Complexity: Theta(n * W) for the 2D tabulation matrix
- Item Choice: Discrete 0 or 1 (strictly indivisible parcel selection)

Edge Cases Handled:
1. Empty parcel dataset (n = 0)
2. Zero vehicle capacity (W = 0)
3. Parcels heavier than total capacity (weight > W)
4. Equal priority values / weights across multiple parcels
5. Fractional weights (safely scaled/rounded to discrete integer units)
"""

from typing import List, Dict, Any, Tuple


def solve_knapsack_01(
    parcels: List[Dict[str, Any]],
    capacity_kg: float,
    weight_key: str = "weight",
    value_key: str = "priority_value"
) -> Dict[str, Any]:
    """
    Solves 0/1 Knapsack payload selection using bottom-up dynamic programming.
    
    Args:
        parcels: List of parcel dictionaries.
        capacity_kg: Vehicle payload capacity in kilograms.
        weight_key: Key for item weight (supports 'weight' or 'weight_kg').
        value_key: Key for item priority value (supports 'priority_value' or 'value').
        
    Returns:
        Dictionary with:
        - 'selected_parcels': List of loaded parcels
        - 'rejected_parcels': List of postponed/rejected parcels
        - 'total_weight': Combined weight of loaded parcels
        - 'total_value': Optimal cumulative priority value
        - 'remaining_capacity': W - total_weight
        - 'capacity': Vehicle capacity W
        - 'dp_table': 2D list of shape (N+1) x (W+1)
        - 'item_labels': Names/IDs of items for row headers
        - 'stats': Number of table cells, operations, execution metrics
        - 'edge_case_notices': List of triggered edge case explanations
    """
    notices = []
    n = len(parcels)
    W = max(0, int(round(capacity_kg)))

    # Edge Case 1: Empty input list
    if n == 0:
        return {
            "selected_parcels": [],
            "rejected_parcels": [],
            "total_weight": 0.0,
            "total_value": 0.0,
            "remaining_capacity": float(W),
            "capacity": W,
            "dp_table": [[0.0] * (W + 1)],
            "item_labels": ["Base (0 items)"],
            "stats": {"n": 0, "W": W, "cells_computed": W + 1, "selected_count": 0, "rejected_count": 0},
            "edge_case_notices": ["Input parcel list is empty. Returned zero-allocation baseline."]
        }

    # Edge Case 2: Zero vehicle capacity
    if W == 0:
        return {
            "selected_parcels": [],
            "rejected_parcels": list(parcels),
            "total_weight": 0.0,
            "total_value": 0.0,
            "remaining_capacity": 0.0,
            "capacity": 0,
            "dp_table": [[0.0]] * (n + 1),
            "item_labels": ["Base"] + [p.get("parcel_id", f"P{i+1}") for i, p in enumerate(parcels)],
            "stats": {"n": n, "W": 0, "cells_computed": n + 1, "selected_count": 0, "rejected_count": n},
            "edge_case_notices": ["Vehicle payload capacity is 0 kg. All parcels rejected."]
        }

    # Extract weights and values with robust type coercion
    weights = []
    values = []
    item_labels = ["Base (0 items)"]

    for i, p in enumerate(parcels):
        w_val = p.get(weight_key)
        if w_val is None:
            w_val = p.get("weight_kg", 1.0)
        try:
            wt_int = max(1, int(round(float(w_val))))
        except (ValueError, TypeError):
            wt_int = 1

        v_val = p.get(value_key)
        if v_val is None:
            v_val = p.get("value", 50.0)
        try:
            val_float = max(0.0, float(v_val))
        except (ValueError, TypeError):
            val_float = 50.0

        weights.append(wt_int)
        values.append(val_float)
        pid = p.get("parcel_id", f"P{i+1}")
        item_labels.append(f"{pid} ({wt_int}kg, v={val_float:.0f})")

        if wt_int > W:
            notices.append(f"Parcel {pid} weight ({wt_int}kg) exceeds vehicle capacity ({W}kg).")

    # Initialize (n + 1) x (W + 1) DP table with 0.0
    dp = [[0.0 for _ in range(W + 1)] for _ in range(n + 1)]

    # Dynamic Programming bottom-up tabulation
    cells_computed = 0
    for i in range(1, n + 1):
        wt_i = weights[i - 1]
        val_i = values[i - 1]

        for w in range(W + 1):
            cells_computed += 1
            if wt_i > w:
                # Item cannot fit into subcapacity w
                dp[i][w] = dp[i - 1][w]
            else:
                # Choose optimal between excluding and including the item
                exclude_val = dp[i - 1][w]
                include_val = dp[i - 1][w - wt_i] + val_i
                dp[i][w] = max(exclude_val, include_val)

    optimal_value = dp[n][W]

    # Backtracking to identify chosen parcel subset
    selected_indices = []
    curr_w = W
    for i in range(n, 0, -1):
        # If value differs from the cell above, item i-1 was included
        if abs(dp[i][curr_w] - dp[i - 1][curr_w]) > 1e-6:
            selected_indices.append(i - 1)
            curr_w -= weights[i - 1]

    selected_indices.reverse()
    selected_set = set(selected_indices)

    selected_parcels = [parcels[idx] for idx in selected_indices]
    rejected_parcels = [parcels[idx] for idx in range(n) if idx not in selected_set]

    total_weight = sum(weights[idx] for idx in selected_indices)
    remaining_capacity = max(0.0, float(W - total_weight))

    return {
        "selected_parcels": selected_parcels,
        "rejected_parcels": rejected_parcels,
        "total_weight": float(total_weight),
        "total_value": round(float(optimal_value), 2),
        "remaining_capacity": float(remaining_capacity),
        "capacity": W,
        "dp_table": dp,
        "item_labels": item_labels,
        "stats": {
            "n": n,
            "W": W,
            "cells_computed": cells_computed,
            "selected_count": len(selected_parcels),
            "rejected_count": len(rejected_parcels),
            "utilization_pct": round((total_weight / max(1, W)) * 100, 2)
        },
        "edge_case_notices": notices
    }
