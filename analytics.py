"""Environmental analytics calculations."""

from typing import Dict, List, Tuple

from recycling import RECYCLABLE_CATEGORIES


def get_area_totals(records: List[Dict]) -> Dict[str, float]:
    """Return total collected waste per area."""
    totals: Dict[str, float] = {}
    for rec in records:
        area = rec["area_name"]
        totals[area] = round(totals.get(area, 0.0) + rec["quantity"], 2)
    return totals


def get_top_waste_areas(
    records: List[Dict], top_n: int = 3
) -> List[Tuple[str, float]]:
    """Return the top N waste-generating areas sorted descending by quantity."""
    totals = get_area_totals(records)
    return sorted(totals.items(), key=lambda x: x[1], reverse=True)[:top_n]


def get_total_waste_collected(records: List[Dict]) -> float:
    """Return total waste collected across all records."""
    return round(sum(r["quantity"] for r in records), 2)


def get_most_common_waste_category(
    records: List[Dict],
) -> Tuple[str, int, float]:
    """Return (category, record_count, total_quantity) for the most frequent waste type.

    Returns ("N/A", 0, 0.0) if there are no records.
    """
    if not records:
        return ("N/A", 0, 0.0)
    counts: Dict[str, int] = {}
    quantities: Dict[str, float] = {}
    for rec in records:
        wtype = rec["waste_type"]
        counts[wtype] = counts.get(wtype, 0) + 1
        quantities[wtype] = round(quantities.get(wtype, 0.0) + rec["quantity"], 2)
    best_type = max(counts.keys(), key=lambda k: (counts[k], quantities[k]))
    return (best_type, counts[best_type], quantities[best_type])


def get_average_waste_per_area(records: List[Dict]) -> float:
    """Return average waste generated per unique area."""
    totals = get_area_totals(records)
    if not totals:
        return 0.0
    return round(sum(totals.values()) / len(totals), 2)


def get_recyclable_vs_non_recyclable(
    records: List[Dict], transactions: List[Dict]
) -> Dict[str, float]:
    """Compare recyclable/recycled waste against non-recyclable waste.

    - collected_recyclable_types: sum of collection records in the 5 recyclable categories
    - collected_non_recyclable_types: sum of collection records marked Non-Recyclable/other
    - actual_recycled: sum of recycling transactions
    - unrecycled_or_non_recyclable: max(total_collected - actual_recycled, 0)
    """
    recyclable_set = {c.lower() for c in RECYCLABLE_CATEGORIES}
    collected_recyclable = 0.0
    collected_non_recyclable = 0.0
    for rec in records:
        if rec["waste_type"].strip().lower() in recyclable_set:
            collected_recyclable += rec["quantity"]
        else:
            collected_non_recyclable += rec["quantity"]

    total_collected = collected_recyclable + collected_non_recyclable
    actual_recycled = sum(tx["quantity"] for tx in transactions)
    unrecycled = max(total_collected - actual_recycled, 0.0)

    return {
        "total_collected": round(total_collected, 2),
        "collected_recyclable_types": round(collected_recyclable, 2),
        "collected_non_recyclable_types": round(collected_non_recyclable, 2),
        "actual_recycled": round(actual_recycled, 2),
        "unrecycled_remainder": round(unrecycled, 2),
    }


def get_low_recycling_areas(
    records: List[Dict],
    transactions: List[Dict],
    threshold_pct: float = 30.0,
) -> List[Tuple[str, float, float, float]]:
    """Return areas whose recycling rate is below threshold_pct.

    Each tuple: (area_name, collected_qty, recycled_qty, recycling_rate_pct).
    """
    area_collected = get_area_totals(records)
    area_recycled: Dict[str, float] = {}
    for tx in transactions:
        area = tx["area_name"]
        area_recycled[area] = round(area_recycled.get(area, 0.0) + tx["quantity"], 2)

    low_areas: List[Tuple[str, float, float, float]] = []
    for area, collected in sorted(area_collected.items()):
        recycled = area_recycled.get(area, 0.0)
        rate = round((recycled / collected) * 100, 2) if collected > 0 else 0.0
        if rate < threshold_pct:
            low_areas.append((area, collected, recycled, rate))
    return low_areas
