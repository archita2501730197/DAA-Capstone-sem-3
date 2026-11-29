"""
ROUTEX - Merge Sort Implementation (Divide and Conquer Paradigm)
Used in Module 3 for package prioritization based on deadline, priority, or priority value.

Algorithmic Characteristics:
- Paradigm: Divide and Conquer
- Recurrence: T(n) = 2T(n/2) + Theta(n)
- Time Complexity:
  * Best Case:    Theta(n log n)
  * Average Case: Theta(n log n)
  * Worst Case:   Theta(n log n)
- Space Complexity: O(n) auxiliary space
- Stability: Stable (preserves original arrival sequence of tied parcels)

Educational features:
- Captures intermediate split and merge stages for visual walkthrough in the UI.
- Records exact comparison counts and recursion depth.
"""

from typing import List, Dict, Any, Tuple, Optional


def merge(
    left: List[Dict[str, Any]],
    right: List[Dict[str, Any]],
    key: str,
    reverse: bool = False,
    stats: Optional[Dict[str, Any]] = None,
    stage_collector: Optional[List[Dict[str, Any]]] = None,
    depth: int = 0
) -> List[Dict[str, Any]]:
    """
    Merges two sorted lists into one sorted list according to key.
    
    Step-by-step logic:
    1. Maintain pointers i for left and j for right.
    2. Compare elements at pointers.
    3. Append smaller (or larger if reverse) to merged list.
    4. Append remaining elements from either list.
    """
    merged = []
    i, j = 0, 0

    while i < len(left) and j < len(right):
        if stats is not None:
            stats["comparisons"] += 1

        val_l = left[i].get(key, 0)
        val_r = right[j].get(key, 0)

        # Handle None or missing keys gracefully
        if val_l is None:
            val_l = 0
        if val_r is None:
            val_r = 0

        condition = (val_l >= val_r) if reverse else (val_l <= val_r)

        if condition:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    # Remaining elements
    while i < len(left):
        merged.append(left[i])
        i += 1
    while j < len(right):
        merged.append(right[j])
        j += 1

    if stage_collector is not None:
        stage_collector.append({
            "stage_type": "merge",
            "depth": depth,
            "left_ids": [x.get("parcel_id", str(idx)) for idx, x in enumerate(left)],
            "right_ids": [x.get("parcel_id", str(idx)) for idx, x in enumerate(right)],
            "merged_ids": [x.get("parcel_id", str(idx)) for idx, x in enumerate(merged)],
            "key": key
        })

    return merged


def merge_sort_recursive(
    items: List[Dict[str, Any]],
    key: str,
    reverse: bool = False,
    stats: Optional[Dict[str, Any]] = None,
    stage_collector: Optional[List[Dict[str, Any]]] = None,
    depth: int = 0
) -> List[Dict[str, Any]]:
    """
    Recursively sorts items using divide and conquer.
    """
    if stats is not None:
        stats["splits"] += 1
        if depth > stats.get("max_depth", 0):
            stats["max_depth"] = depth

    # Base Case: Array with 0 or 1 elements is already sorted
    if len(items) <= 1:
        return list(items)

    # 1. Divide: compute midpoint
    mid = len(items) // 2
    left_sub = items[:mid]
    right_sub = items[mid:]

    if stage_collector is not None:
        stage_collector.append({
            "stage_type": "split",
            "depth": depth,
            "original_len": len(items),
            "left_len": len(left_sub),
            "right_len": len(right_sub),
            "left_sample": [x.get("parcel_id", "") for x in left_sub[:3]],
            "right_sample": [x.get("parcel_id", "") for x in right_sub[:3]],
        })

    # 2. Conquer: recursively sort left and right halves
    sorted_left = merge_sort_recursive(left_sub, key, reverse, stats, stage_collector, depth + 1)
    sorted_right = merge_sort_recursive(right_sub, key, reverse, stats, stage_collector, depth + 1)

    # 3. Combine: merge the two sorted halves
    return merge(sorted_left, sorted_right, key, reverse, stats, stage_collector, depth)


def merge_sort(
    parcels: List[Dict[str, Any]],
    key: str = "deadline",
    reverse: bool = False
) -> List[Dict[str, Any]]:
    """
    Pure manual merge sort without side-effects.
    """
    stats = {"comparisons": 0, "splits": 0, "max_depth": 0}
    return merge_sort_recursive(parcels, key=key, reverse=reverse, stats=stats)


def sort_parcels_with_trace(
    parcels: List[Dict[str, Any]],
    sort_by: str = "deadline",
    reverse: Optional[bool] = None
) -> Tuple[List[Dict[str, Any]], Dict[str, Any], List[Dict[str, Any]]]:
    """
    Public entry point for Module 3.
    
    Supported criteria:
    - 'deadline': Earliest delivery deadline first (ascending)
    - 'priority': Highest priority first (descending: Critical > High > Medium > Low)
    - 'priority_value': Highest priority numerical value first (descending)
    
    Returns:
        (sorted_parcels, statistics_dict, intermediate_stages_list)
    """
    # Map priority text string to numeric rank for robust comparisons
    priority_order = {"Critical": 4, "High": 3, "Medium": 2, "Low": 1}

    enriched = []
    for p in parcels:
        p_copy = dict(p)
        # Numerical rank helper (supports both string labels and integer priorities)
        p_prio = p_copy.get("priority", "Medium")
        if isinstance(p_prio, (int, float)):
            p_rank = float(p_prio)
        else:
            p_rank = priority_order.get(str(p_prio).strip().capitalize(), 2)
        p_copy["_priority_rank"] = p_rank

        # Ensure numerical weight, value, and deadline
        dl_raw = p_copy.get("deadline", p_copy.get("deadline_hours", 12.0))
        try:
            p_copy["deadline"] = float(dl_raw)
        except (ValueError, TypeError):
            p_copy["deadline"] = 12.0

        val_raw = p_copy.get("priority_value", p_copy.get("value", 50.0))
        try:
            p_copy["priority_value"] = float(val_raw)
        except (ValueError, TypeError):
            p_copy["priority_value"] = 50.0

        wt_raw = p_copy.get("weight", p_copy.get("weight_kg", 1.0))
        try:
            wt_float = max(0.1, float(wt_raw))
        except (ValueError, TypeError):
            wt_float = 1.0
        p_copy["ratio"] = round(p_copy["priority_value"] / wt_float, 2)

        enriched.append(p_copy)

    # Configure sort parameters
    stats = {"comparisons": 0, "splits": 0, "max_depth": 0, "n_items": len(parcels)}
    stages: List[Dict[str, Any]] = []

    if sort_by in ("deadline", "deadline_hours"):
        actual_key = "deadline"
        is_reverse = False if reverse is None else reverse
    elif sort_by == "priority":
        actual_key = "_priority_rank"
        is_reverse = True if reverse is None else reverse
    elif sort_by in ("priority_value", "value"):
        actual_key = "priority_value"
        is_reverse = True if reverse is None else reverse
    elif sort_by == "ratio":
        actual_key = "ratio"
        is_reverse = True if reverse is None else reverse
    else:
        actual_key = sort_by
        is_reverse = False if reverse is None else reverse

    sorted_list = merge_sort_recursive(
        enriched,
        key=actual_key,
        reverse=is_reverse,
        stats=stats,
        stage_collector=stages,
        depth=0
    )

    # Clean internal temporary helper keys
    clean_sorted = []
    for p in sorted_list:
        p_clean = dict(p)
        p_clean.pop("_priority_rank", None)
        clean_sorted.append(p_clean)

    stats["sort_key"] = sort_by
    stats["reverse"] = is_reverse
    return clean_sorted, stats, stages


# Backward compatibility alias
def sort_parcels(parcels: List[Dict[str, Any]], criterion: str = "deadline"):
    sorted_p, stats, _ = sort_parcels_with_trace(parcels, sort_by=criterion)
    return sorted_p, stats
