"""Waste collection record management."""

from typing import Dict, List, Optional

WASTE_TYPES = [
    "Plastic",
    "Paper",
    "Metal",
    "Glass",
    "Organic",
    "Non-Recyclable",
]

VALID_STATUSES = ["Collected", "Pending"]


def find_record_by_id(records: List[Dict], record_id: str) -> Optional[Dict]:
    """Return the collection record matching record_id (case-insensitive), or None."""
    target = record_id.strip().lower()
    for rec in records:
        if rec["record_id"].strip().lower() == target:
            return rec
    return None


def add_collection_record(
    records: List[Dict],
    record_id: str,
    area_name: str,
    waste_type: str,
    quantity: float,
    collection_date: str,
    status: str = "Collected",
) -> Dict:
    """Validate and append a new collection record."""
    rid = record_id.strip()
    if not rid:
        raise ValueError("Record ID cannot be empty.")
    if find_record_by_id(records, rid) is not None:
        raise ValueError(f"Record ID '{rid}' already exists.")
    area = area_name.strip()
    if not area:
        raise ValueError("Area Name cannot be empty.")
    if quantity <= 0:
        raise ValueError("Quantity must be greater than 0.")
    if status not in VALID_STATUSES:
        raise ValueError(f"Status must be one of: {', '.join(VALID_STATUSES)}.")

    record = {
        "record_id": rid,
        "area_name": area,
        "waste_type": waste_type.strip(),
        "quantity": round(float(quantity), 2),
        "collection_date": collection_date.strip(),
        "status": status,
    }
    records.append(record)
    return record


def search_records(records: List[Dict], query: str) -> List[Dict]:
    """Search collection records by Record ID or Area Name (case-insensitive)."""
    q = query.strip().lower()
    if not q:
        return []
    return [
        rec
        for rec in records
        if q in rec["record_id"].lower() or q in rec["area_name"].lower()
    ]


def update_collection_record(
    records: List[Dict],
    record_id: str,
    area_name: Optional[str] = None,
    waste_type: Optional[str] = None,
    quantity: Optional[float] = None,
    collection_date: Optional[str] = None,
    status: Optional[str] = None,
) -> Dict:
    """Update fields of an existing collection record."""
    rec = find_record_by_id(records, record_id)
    if rec is None:
        raise ValueError(f"Record ID '{record_id}' not found.")

    if area_name is not None and area_name.strip():
        rec["area_name"] = area_name.strip()
    if waste_type is not None and waste_type.strip():
        rec["waste_type"] = waste_type.strip()
    if quantity is not None:
        if quantity <= 0:
            raise ValueError("Quantity must be greater than 0.")
        rec["quantity"] = round(float(quantity), 2)
    if collection_date is not None and collection_date.strip():
        rec["collection_date"] = collection_date.strip()
    if status is not None and status.strip():
        if status not in VALID_STATUSES:
            raise ValueError(f"Status must be one of: {', '.join(VALID_STATUSES)}.")
        rec["status"] = status
    return rec


def get_pending_areas(records: List[Dict]) -> Dict[str, List[Dict]]:
    """Return a mapping of area_name -> list of pending collection records."""
    pending: Dict[str, List[Dict]] = {}
    for rec in records:
        if rec.get("status", "Collected") == "Pending":
            pending.setdefault(rec["area_name"], []).append(rec)
    return pending


def get_waste_type_summary(records: List[Dict]) -> Dict[str, Dict[str, float]]:
    """Return record count and total quantity grouped by waste_type."""
    summary: Dict[str, Dict[str, float]] = {}
    for rec in records:
        wtype = rec["waste_type"]
        if wtype not in summary:
            summary[wtype] = {"count": 0, "total_quantity": 0.0}
        summary[wtype]["count"] += 1
        summary[wtype]["total_quantity"] = round(
            summary[wtype]["total_quantity"] + rec["quantity"], 2
        )
    return summary


def format_records_table(records: List[Dict]) -> str:
    """Format collection records as a plain-text CLI table."""
    if not records:
        return "No collection records found."
    headers = ["Record ID", "Area Name", "Waste Type", "Qty (kg)", "Date", "Status"]
    rows = [
        [
            r["record_id"],
            r["area_name"],
            r["waste_type"],
            f"{r['quantity']:.2f}",
            r["collection_date"],
            r.get("status", "Collected"),
        ]
        for r in records
    ]
    widths = [
        max(len(headers[i]), *(len(row[i]) for row in rows))
        for i in range(len(headers))
    ]
    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    fmt = "| " + " | ".join(f"{{:<{w}}}" for w in widths) + " |"
    lines = [sep, fmt.format(*headers), sep]
    for row in rows:
        lines.append(fmt.format(*row))
    lines.append(sep)
    return "\n".join(lines)
