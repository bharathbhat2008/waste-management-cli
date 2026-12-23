"""CSV and JSON persistence helpers for waste collection and recycling data."""

import csv
import json
import os
from typing import Dict, List

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DATA_DIR = os.path.join(PROJECT_ROOT, "data")
COLLECTIONS_CSV = "collections.csv"
RECYCLING_JSON = "recycling.json"

COLLECTION_FIELDS = [
    "record_id",
    "area_name",
    "waste_type",
    "quantity",
    "collection_date",
    "status",
]


def ensure_dir(path: str) -> None:
    """Create directory if it does not exist."""
    os.makedirs(path, exist_ok=True)


def save_collections_csv(
    records: List[Dict], data_dir: str = DEFAULT_DATA_DIR
) -> str:
    """Save collection records to CSV and return the file path."""
    ensure_dir(data_dir)
    filepath = os.path.join(data_dir, COLLECTIONS_CSV)
    with open(filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLLECTION_FIELDS)
        writer.writeheader()
        for rec in records:
            writer.writerow(
                {
                    "record_id": rec["record_id"],
                    "area_name": rec["area_name"],
                    "waste_type": rec["waste_type"],
                    "quantity": rec["quantity"],
                    "collection_date": rec["collection_date"],
                    "status": rec.get("status", "Collected"),
                }
            )
    return filepath


def load_collections_csv(data_dir: str = DEFAULT_DATA_DIR) -> List[Dict]:
    """Load collection records from CSV. Returns empty list if file missing."""
    filepath = os.path.join(data_dir, COLLECTIONS_CSV)
    if not os.path.exists(filepath):
        return []
    records: List[Dict] = []
    with open(filepath, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(
                {
                    "record_id": row["record_id"],
                    "area_name": row["area_name"],
                    "waste_type": row["waste_type"],
                    "quantity": float(row["quantity"]),
                    "collection_date": row["collection_date"],
                    "status": row.get("status") or "Collected",
                }
            )
    return records


def save_recycling_json(
    transactions: List[Dict], data_dir: str = DEFAULT_DATA_DIR
) -> str:
    """Save recycling transactions to JSON and return the file path."""
    ensure_dir(data_dir)
    filepath = os.path.join(data_dir, RECYCLING_JSON)
    with open(filepath, mode="w", encoding="utf-8") as f:
        json.dump(transactions, f, indent=2)
    return filepath


def load_recycling_json(data_dir: str = DEFAULT_DATA_DIR) -> List[Dict]:
    """Load recycling transactions from JSON. Returns empty list if file missing."""
    filepath = os.path.join(data_dir, RECYCLING_JSON)
    if not os.path.exists(filepath):
        return []
    with open(filepath, mode="r", encoding="utf-8") as f:
        data = json.load(f)
    for item in data:
        item["quantity"] = float(item["quantity"])
    return data
