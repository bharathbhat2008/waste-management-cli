
"""Generates waste management and environmental reports."""

import os
from datetime import datetime

from analytics import (
    get_area_totals,
    get_average_waste_per_area,
    get_low_recycling_areas,
    get_most_common_waste_category,
    get_recyclable_vs_non_recyclable,
    get_top_waste_areas,
    get_total_waste_collected,
)

from collection import get_pending_areas, get_waste_type_summary
from recycling import calculate_recyclable_quantity, calculate_recycling_percentage
from storage import ensure_dir


# Find the project folder and reports folder
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_REPORTS_DIR = os.path.join(PROJECT_ROOT, "reports")


# --------------------------------------------------
# 1. AREA-WISE REPORT
# --------------------------------------------------

def build_area_wise_report(records, transactions):

    # Calculate total collected waste for each area
    area_collected = get_area_totals(records)

    # Calculate total recycled waste for each area
    area_recycled = {}

    for tx in transactions:
        area = tx["area_name"]
        quantity = tx["quantity"]

        if area not in area_recycled:
            area_recycled[area] = 0.0

        area_recycled[area] += quantity
        area_recycled[area] = round(area_recycled[area], 2)

    # Find areas with pending collections
    pending = get_pending_areas(records)

    # Combine all area names from both datasets
    all_areas = sorted(set(area_collected) | set(area_recycled))

    # Start building the report
    lines = [
        "=" * 68,
        "AREA-WISE WASTE REPORT",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "=" * 68,
    ]

    # Check whether any area data exists
    if not all_areas:
        lines.append("No area data available.")
        return "\n".join(lines)

    # Table heading
    header = f"{'Area Name':<22} {'Collected(kg)':>13} {'Recycled(kg)':>13} {'Rate(%)':>9} {'Pending':>8}"

    lines.append(header)
    lines.append("-" * 68)

    # Add information for each area
    for area in all_areas:

        col = area_collected.get(area, 0.0)
        rec = area_recycled.get(area, 0.0)

        # Calculate recycling percentage
        if col > 0:
            rate = (rec / col) * 100
        else:
            rate = 0.0

        # Count pending collections
        pend_count = len(pending.get(area, []))

        lines.append(
            f"{area:<22} {col:>13.2f} {rec:>13.2f} {rate:>8.2f}% {pend_count:>8}"
        )

    lines.append("=" * 68)

    return "\n".join(lines)


# --------------------------------------------------
# 2. ENVIRONMENTAL PERFORMANCE REPORT
# --------------------------------------------------

def build_environmental_performance_report(
    records,
    transactions,
    low_rate_threshold=30.0
):

    # Get all the required calculations
    total_collected = get_total_waste_collected(records)

    total_recycled, cat_breakdown = calculate_recyclable_quantity(transactions)

    recycling_pct = calculate_recycling_percentage(records, transactions)

    avg_per_area = get_average_waste_per_area(records)

    common_cat, common_cnt, common_qty = get_most_common_waste_category(records)

    top_3 = get_top_waste_areas(records, 3)

    rec_vs_non = get_recyclable_vs_non_recyclable(records, transactions)

    low_areas = get_low_recycling_areas(
        records, transactions, low_rate_threshold
    )

    type_summary = get_waste_type_summary(records)

    # Start writing the report
    lines = [
        "=" * 68,
        "ENVIRONMENTAL PERFORMANCE REPORT",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "=" * 68,
        f"Total Collection Records     : {len(records)}",
        f"Total Recycling Transactions : {len(transactions)}",
        f"Total Waste Collected        : {total_collected:.2f} kg",
        f"Total Waste Recycled         : {total_recycled:.2f} kg",
        f"Overall Recycling Rate       : {recycling_pct:.2f}%",
        f"Average Waste per Area       : {avg_per_area:.2f} kg",
        f"Most Common Waste Category   : {common_cat} ({common_cnt} records, {common_qty:.2f} kg)",
        "",
        "--- Recyclable vs Non-Recyclable Breakdown ---",
        f"  Collected (Recyclable Categories)     : {rec_vs_non['collected_recyclable_types']:.2f} kg",
        f"  Collected (Non-Recyclable Category)   : {rec_vs_non['collected_non_recyclable_types']:.2f} kg",
        f"  Actually Recycled (Transactions)      : {rec_vs_non['actual_recycled']:.2f} kg",
        f"  Unrecycled / Remaining Waste          : {rec_vs_non['unrecycled_remainder']:.2f} kg",
        "",
        "--- Top 3 Waste-Generating Areas ---",
    ]

    # Display the top 3 areas
    if top_3:
        for idx, (area, qty) in enumerate(top_3, start=1):
            lines.append(f"  {idx}. {area}: {qty:.2f} kg")
    else:
        lines.append("  No collection data.")

    # Display waste category summary
    lines.append("")
    lines.append("--- Waste-Type-Wise Collection ---")

    if type_summary:
        for wtype, info in sorted(type_summary.items()):
            lines.append(
                f"  {wtype:<16}: {info['count']} records, {info['total_quantity']:.2f} kg"
            )
    else:
        lines.append("  No collection data.")

    # Display recycled material breakdown
    lines.append("")
    lines.append("--- Recycled Material Breakdown ---")

    for cat, qty in cat_breakdown.items():
        lines.append(f"  {cat:<16}: {qty:.2f} kg")

    # Display areas with low recycling rates
    lines.append("")
    lines.append(f"--- Areas with Low Recycling Rate (< {low_rate_threshold:.1f}%) ---")

    if low_areas:
        for area, col, rec, rate in low_areas:
            lines.append(
                f"  {area}: {rate:.2f}% (Recycled {rec:.2f} kg / Collected {col:.2f} kg)"
            )
    else:
        lines.append("  None.")

    lines.append("=" * 68)

    return "\n".join(lines)


# --------------------------------------------------
# 3. SAVE REPORT TO FILE
# --------------------------------------------------

def save_report_to_file(content, filename, reports_dir=DEFAULT_REPORTS_DIR):

    # Make sure the reports folder exists
    ensure_dir(reports_dir)

    # Create the complete file path
    filepath = os.path.join(reports_dir, filename)

    # Write the report into the file
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    return filepath
