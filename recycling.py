"""Recycling transaction management and classification."""

from typing import Dict, List, Optional, Tuple

RECYCLABLE_CATEGORIES = ["Plastic", "Paper", "Metal", "Glass", "Organic"]


def find_recycling_by_id(
    transactions: List[Dict], recycling_id: str
) -> Optional[Dict]:
    """Return the recycling transaction matching recycling_id, or None."""
    target = recycling_id.strip().lower()
    for tx in transactions:
        if tx["recycling_id"].strip().lower() == target:
            return tx
    return None


def classify_waste_category(category: str) -> str:
    """Validate and normalize a waste category into one of the 5 recyclable classes."""
    cleaned = category.strip().lower()
    for valid in RECYCLABLE_CATEGORIES:
        if valid.lower() == cleaned:
            return valid
    raise ValueError(
        f"Invalid category '{category}'. Must be one of: {', '.join(RECYCLABLE_CATEGORIES)}."
    )


def add_recycling_record(
    transactions: List[Dict],
    recycling_id: str,
    area_name: str,
    category: str,
    quantity: float,
    date: str,
) -> Dict:
    """Validate and append a new recycling transaction."""
    rid = recycling_id.strip()
    if not rid:
        raise ValueError("Recycling ID cannot be empty.")
    if find_recycling_by_id(transactions, rid) is not None:
        raise ValueError(f"Recycling ID '{rid}' already exists.")
    area = area_name.strip()
    if not area:
        raise ValueError("Area Name cannot be empty.")
    normalized_cat = classify_waste_category(category)
    if quantity <= 0:
        raise ValueError("Quantity must be greater than 0.")

    tx = {
        "recycling_id": rid,
        "area_name": area,
        "category": normalized_cat,
        "quantity": round(float(quantity), 2),
        "date": date.strip(),
    }
    transactions.append(tx)
    return tx


def update_recycling_record(
    transactions: List[Dict],
    recycling_id: str,
    area_name: Optional[str] = None,
    category: Optional[str] = None,
    quantity: Optional[float] = None,
    date: Optional[str] = None,
) -> Dict:
    """Update fields of an existing recycling transaction."""
    tx = find_recycling_by_id(transactions, recycling_id)
    if tx is None:
        raise ValueError(f"Recycling ID '{recycling_id}' not found.")

    if area_name is not None and area_name.strip():
        tx["area_name"] = area_name.strip()
    if category is not None and category.strip():
        tx["category"] = classify_waste_category(category)
    if quantity is not None:
        if quantity <= 0:
            raise ValueError("Quantity must be greater than 0.")
        tx["quantity"] = round(float(quantity), 2)
    if date is not None and date.strip():
        tx["date"] = date.strip()
    return tx


def calculate_recyclable_quantity(
    transactions: List[Dict],
) -> Tuple[float, Dict[str, float]]:
    """Return total recycled quantity and breakdown by recyclable category."""
    breakdown: Dict[str, float] = {cat: 0.0 for cat in RECYCLABLE_CATEGORIES}
    total = 0.0
    for tx in transactions:
        cat = tx["category"]
        qty = float(tx["quantity"])
        breakdown[cat] = round(breakdown.get(cat, 0.0) + qty, 2)
        total = round(total + qty, 2)
    return total, breakdown


def get_max_waste_areas(records: List[Dict]) -> Tuple[List[str], float]:
    """Identify the area(s) generating the maximum total collected waste."""
    if not records:
        return [], 0.0
    totals: Dict[str, float] = {}
    for rec in records:
        totals[rec["area_name"]] = round(
            totals.get(rec["area_name"], 0.0) + rec["quantity"], 2
        )
    max_qty = max(totals.values())
    top_areas = [area for area, qty in totals.items() if qty == max_qty]
    return top_areas, max_qty


def calculate_recycling_percentage(
    records: List[Dict], transactions: List[Dict]
) -> float:
    """Calculate overall recycling percentage = (recycled / collected) * 100."""
    total_collected = sum(r["quantity"] for r in records)
    if total_collected <= 0:
        return 0.0
    total_recycled = sum(tx["quantity"] for tx in transactions)
    return round((total_recycled / total_collected) * 100, 2)


def format_recycling_table(transactions: List[Dict]) -> str:
    """Format recycling transactions as a plain-text CLI table."""
    if not transactions:
        return "No recycling transactions found."
    headers = ["Recycling ID", "Area Name", "Category", "Qty (kg)", "Date"]
    rows = [
        [
            t["recycling_id"],
            t["area_name"],
            t["category"],
            f"{t['quantity']:.2f}",
            t["date"],
        ]
        for t in transactions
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
