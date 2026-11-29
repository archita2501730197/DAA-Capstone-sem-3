"""
ROUTEX - Parcel Management System (Module 2)
Provides full CRUD, validation, search, filtering, and CSV import/export capabilities.

Each parcel contains:
- parcel_id: Unique identifier (e.g., 'PKG-1001')
- customer_name: Recipient full name
- delivery_location: Descriptive zone name
- delivery_node: Graph vertex identifier (e.g., 'Zone_North')
- weight: Parcel weight in kg (integer/float > 0)
- deadline: Delivery deadline in hours from dispatch (float > 0)
- priority: Categorical label ('Critical', 'High', 'Medium', 'Low')
- priority_value: Numerical utility score (10 to 300)
"""

import pandas as pd
import io
import random
from typing import List, Dict, Any, Optional, Tuple


DEFAULT_SAMPLE_PARCELS: List[Dict[str, Any]] = [
    {"parcel_id": "PKG-1001", "customer_name": "Aarav Sharma", "delivery_location": "North Business District", "delivery_node": "Zone_North", "weight": 4, "deadline": 2.5, "priority": "Critical", "priority_value": 240},
    {"parcel_id": "PKG-1002", "customer_name": "Priya Patel", "delivery_location": "East Residential Heights", "delivery_node": "Zone_East", "weight": 7, "deadline": 5.0, "priority": "High", "priority_value": 180},
    {"parcel_id": "PKG-1003", "customer_name": "Rahul Verma", "delivery_location": "South Tech Park", "delivery_node": "Zone_South", "weight": 12, "deadline": 3.0, "priority": "Critical", "priority_value": 290},
    {"parcel_id": "PKG-1004", "customer_name": "Ananya Iyer", "delivery_location": "West Harbor Docks", "delivery_node": "Zone_West", "weight": 3, "deadline": 8.0, "priority": "Medium", "priority_value": 95},
    {"parcel_id": "PKG-1005", "customer_name": "Rohan Deshmukh", "delivery_location": "North-East University", "delivery_node": "Zone_NorthEast", "weight": 6, "deadline": 4.5, "priority": "High", "priority_value": 170},
    {"parcel_id": "PKG-1006", "customer_name": "Sneha Nair", "delivery_location": "South-East Medical Center", "delivery_node": "Zone_SouthEast", "weight": 2, "deadline": 1.5, "priority": "Critical", "priority_value": 300},
    {"parcel_id": "PKG-1007", "customer_name": "Vikram Singh", "delivery_location": "South-West Airport Cargo", "delivery_node": "Zone_SouthWest", "weight": 15, "deadline": 10.0, "priority": "Low", "priority_value": 80},
    {"parcel_id": "PKG-1008", "customer_name": "Isha Mehta", "delivery_location": "North-West Suburbs", "delivery_node": "Zone_NorthWest", "weight": 5, "deadline": 6.0, "priority": "Medium", "priority_value": 110},
    {"parcel_id": "PKG-1009", "customer_name": "Aditya Reddy", "delivery_location": "Mid-East Commercial Plaza", "delivery_node": "Zone_MidEast", "weight": 8, "deadline": 3.5, "priority": "High", "priority_value": 210},
    {"parcel_id": "PKG-1010", "customer_name": "Neha Joshi", "delivery_location": "Mid-West Downtown", "delivery_node": "Zone_MidWest", "weight": 10, "deadline": 7.0, "priority": "Medium", "priority_value": 130},
    {"parcel_id": "PKG-1011", "customer_name": "Karan Gupta", "delivery_location": "Mid-North Transit Hub", "delivery_node": "Zone_MidNorth", "weight": 3, "deadline": 2.0, "priority": "Critical", "priority_value": 260},
    {"parcel_id": "PKG-1012", "customer_name": "Meera Chopra", "delivery_location": "Mid-South Industrial Zone", "delivery_node": "Zone_MidSouth", "weight": 9, "deadline": 9.0, "priority": "Low", "priority_value": 75},
    {"parcel_id": "PKG-1013", "customer_name": "Arjun Rao", "delivery_location": "North Business District", "delivery_node": "Zone_North", "weight": 5, "deadline": 4.0, "priority": "High", "priority_value": 195},
    {"parcel_id": "PKG-1014", "customer_name": "Pooja Hegde", "delivery_location": "South Tech Park", "delivery_node": "Zone_South", "weight": 8, "deadline": 6.5, "priority": "Medium", "priority_value": 140},
    {"parcel_id": "PKG-1015", "customer_name": "Kabir Sen", "delivery_location": "East Residential Heights", "delivery_node": "Zone_East", "weight": 11, "deadline": 11.0, "priority": "Low", "priority_value": 60},
    {"parcel_id": "PKG-1016", "customer_name": "Tanvi Bhat", "delivery_location": "South-East Medical Center", "delivery_node": "Zone_SouthEast", "weight": 4, "deadline": 2.2, "priority": "Critical", "priority_value": 280},
    {"parcel_id": "PKG-1017", "customer_name": "Dev Kapoor", "delivery_location": "West Harbor Docks", "delivery_node": "Zone_West", "weight": 14, "deadline": 8.5, "priority": "Medium", "priority_value": 125},
    {"parcel_id": "PKG-1018", "customer_name": "Riya Sundaram", "delivery_location": "North-West Suburbs", "delivery_node": "Zone_NorthWest", "weight": 7, "deadline": 5.5, "priority": "High", "priority_value": 175},
    {"parcel_id": "PKG-1019", "customer_name": "Varun Malhotra", "delivery_location": "Mid-East Commercial Plaza", "delivery_node": "Zone_MidEast", "weight": 6, "deadline": 3.8, "priority": "High", "priority_value": 190},
    {"parcel_id": "PKG-1020", "customer_name": "Shreya Mukherjee", "delivery_location": "Mid-West Downtown", "delivery_node": "Zone_MidWest", "weight": 2, "deadline": 1.8, "priority": "Critical", "priority_value": 270},
]


class ParcelManager:
    """Manages parcel inventory, validation, mutations, and export."""

    def __init__(self, initial_parcels: Optional[List[Dict[str, Any]]] = None):
        if initial_parcels is not None:
            self._parcels = [dict(p) for p in initial_parcels]
        else:
            self._parcels = [dict(p) for p in DEFAULT_SAMPLE_PARCELS]

    def get_all(self) -> List[Dict[str, Any]]:
        """Returns deep copy of current parcel list."""
        return [dict(p) for p in self._parcels]

    def to_dataframe(self) -> pd.DataFrame:
        """Converts parcels into a structured Pandas DataFrame."""
        return pd.DataFrame(self.get_all())

    def get_by_id(self, parcel_id: str) -> Optional[Dict[str, Any]]:
        for p in self._parcels:
            if p["parcel_id"] == parcel_id:
                return dict(p)
        return None

    def validate_parcel(self, parcel: Dict[str, Any], is_new: bool = True) -> Tuple[bool, str]:
        """Validates all fields of a parcel entry."""
        pid = str(parcel.get("parcel_id", "")).strip()
        if not pid:
            return False, "Parcel ID cannot be empty."

        if is_new and any(p["parcel_id"] == pid for p in self._parcels):
            return False, f"Parcel ID '{pid}' already exists."

        cust = str(parcel.get("customer_name", "")).strip()
        if not cust:
            return False, "Customer Name cannot be empty."

        node = str(parcel.get("delivery_node", "")).strip()
        if not node:
            return False, "Delivery Location Node must be specified."

        # Weight validation
        try:
            wt = float(parcel.get("weight", 0))
            if wt <= 0:
                return False, "Weight must be greater than 0 kg."
        except (ValueError, TypeError):
            return False, "Weight must be a valid positive number."

        # Deadline validation
        try:
            dl = float(parcel.get("deadline", 0))
            if dl <= 0:
                return False, "Deadline must be greater than 0 hours."
        except (ValueError, TypeError):
            return False, "Deadline must be a valid positive number."

        # Priority validation
        valid_priorities = ["Critical", "High", "Medium", "Low"]
        prio = str(parcel.get("priority", "Medium")).strip().capitalize()
        if prio not in valid_priorities:
            return False, f"Priority must be one of: {', '.join(valid_priorities)}."

        # Priority Value validation
        try:
            val = float(parcel.get("priority_value", 0))
            if val < 0:
                return False, "Priority Value cannot be negative."
        except (ValueError, TypeError):
            return False, "Priority Value must be a valid number."

        return True, ""

    def add_parcel(self, parcel: Dict[str, Any]) -> Tuple[bool, str]:
        """Validates and adds a new parcel."""
        is_valid, msg = self.validate_parcel(parcel, is_new=True)
        if not is_valid:
            return False, msg

        clean_p = {
            "parcel_id": str(parcel["parcel_id"]).strip(),
            "customer_name": str(parcel["customer_name"]).strip(),
            "delivery_location": str(parcel.get("delivery_location", parcel["delivery_node"])).strip(),
            "delivery_node": str(parcel["delivery_node"]).strip(),
            "weight": int(round(float(parcel["weight"]))),
            "deadline": round(float(parcel["deadline"]), 1),
            "priority": str(parcel["priority"]).strip().capitalize(),
            "priority_value": float(parcel["priority_value"])
        }
        self._parcels.append(clean_p)
        return True, f"Parcel {clean_p['parcel_id']} added successfully."

    def update_parcel(self, parcel_id: str, updated_fields: Dict[str, Any]) -> Tuple[bool, str]:
        """Updates fields of an existing parcel."""
        idx = next((i for i, p in enumerate(self._parcels) if p["parcel_id"] == parcel_id), None)
        if idx is None:
            return False, f"Parcel ID '{parcel_id}' not found."

        merged = dict(self._parcels[idx])
        merged.update(updated_fields)
        merged["parcel_id"] = parcel_id  # Immutable ID

        is_valid, msg = self.validate_parcel(merged, is_new=False)
        if not is_valid:
            return False, msg

        self._parcels[idx] = {
            "parcel_id": parcel_id,
            "customer_name": str(merged["customer_name"]).strip(),
            "delivery_location": str(merged.get("delivery_location", merged["delivery_node"])).strip(),
            "delivery_node": str(merged["delivery_node"]).strip(),
            "weight": int(round(float(merged["weight"]))),
            "deadline": round(float(merged["deadline"]), 1),
            "priority": str(merged["priority"]).strip().capitalize(),
            "priority_value": float(merged["priority_value"])
        }
        return True, f"Parcel {parcel_id} updated successfully."

    def delete_parcel(self, parcel_id: str) -> Tuple[bool, str]:
        """Deletes a parcel by ID."""
        initial_len = len(self._parcels)
        self._parcels = [p for p in self._parcels if p["parcel_id"] != parcel_id]
        if len(self._parcels) < initial_len:
            return True, f"Parcel {parcel_id} removed."
        return False, f"Parcel {parcel_id} not found."

    def search_and_filter(
        self,
        query: str = "",
        priority_filter: Optional[str] = None,
        node_filter: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Filters parcels by keyword, priority, and node."""
        results = self.get_all()
        q = query.strip().lower()

        if q:
            results = [
                p for p in results
                if (q in p["parcel_id"].lower() or
                    q in p["customer_name"].lower() or
                    q in p["delivery_location"].lower() or
                    q in p["delivery_node"].lower())
            ]

        if priority_filter and priority_filter != "All":
            results = [p for p in results if p["priority"] == priority_filter]

        if node_filter and node_filter != "All":
            results = [p for p in results if p["delivery_node"] == node_filter]

        return results

    def import_from_csv(self, file_content: str) -> Tuple[int, int, List[str]]:
        """
        Parses and imports parcels from CSV text.
        Returns: (success_count, error_count, error_messages)
        """
        try:
            df = pd.read_csv(io.StringIO(file_content))
        except Exception as e:
            return 0, 1, [f"Failed to read CSV format: {str(e)}"]

        success = 0
        errors = []
        new_parcels = []

        # Column mapping helper
        col_map = {
            "id": "parcel_id", "pkg_id": "parcel_id", "tracking_id": "parcel_id",
            "name": "customer_name", "customer": "customer_name",
            "location": "delivery_location", "dest": "delivery_node", "node": "delivery_node",
            "wt": "weight", "weight_kg": "weight",
            "dl": "deadline", "hours": "deadline", "deadline_hours": "deadline",
            "prio": "priority", "importance": "priority",
            "val": "priority_value", "value": "priority_value", "utility": "priority_value"
        }
        renamed_df = df.rename(columns={c: col_map.get(c.lower().strip(), c) for c in df.columns})

        for idx, row in renamed_df.iterrows():
            p_dict = row.to_dict()
            pid = str(p_dict.get("parcel_id", f"CSV-{idx+1}")).strip()
            p_dict["parcel_id"] = pid
            if not p_dict.get("customer_name"):
                p_dict["customer_name"] = f"Client {pid}"
            if not p_dict.get("delivery_node"):
                p_dict["delivery_node"] = "Zone_North"
            if not p_dict.get("delivery_location"):
                p_dict["delivery_location"] = str(p_dict["delivery_node"])

            is_valid, msg = self.validate_parcel(p_dict, is_new=False)
            if is_valid:
                # Overwrite or add
                clean_p = {
                    "parcel_id": pid,
                    "customer_name": str(p_dict["customer_name"]).strip(),
                    "delivery_location": str(p_dict["delivery_location"]).strip(),
                    "delivery_node": str(p_dict["delivery_node"]).strip(),
                    "weight": int(round(float(p_dict.get("weight", 5)))),
                    "deadline": round(float(p_dict.get("deadline", 6.0)), 1),
                    "priority": str(p_dict.get("priority", "Medium")).capitalize(),
                    "priority_value": float(p_dict.get("priority_value", 100.0))
                }
                new_parcels.append(clean_p)
                success += 1
            else:
                errors.append(f"Row {idx+1} ({pid}): {msg}")

        if success > 0:
            # Merge with existing
            existing_map = {p["parcel_id"]: p for p in self._parcels}
            for np in new_parcels:
                existing_map[np["parcel_id"]] = np
            self._parcels = list(existing_map.values())

        return success, len(errors), errors

    def export_to_csv(self) -> str:
        """Exports current parcels to CSV formatted string."""
        df = self.to_dataframe()
        return df.to_csv(index=False)
