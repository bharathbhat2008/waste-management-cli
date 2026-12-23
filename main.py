"""CLI entry point for the Waste Collection & Recycling Management System."""

from datetime import datetime
from typing import Dict, List

from analytics import (
    get_average_waste_per_area,
    get_low_recycling_areas,
    get_most_common_waste_category,
    get_recyclable_vs_non_recyclable,
    get_top_waste_areas,
    get_total_waste_collected,
)
from collection import (
    VALID_STATUSES,
    WASTE_TYPES,
    add_collection_record,
    format_records_table,
    get_pending_areas,
    get_waste_type_summary,
    search_records,
    update_collection_record,
)
from recycling import (
    RECYCLABLE_CATEGORIES,
    add_recycling_record,
    calculate_recyclable_quantity,
    calculate_recycling_percentage,
    format_recycling_table,
    get_max_waste_areas,
    update_recycling_record,
)
from reports import (
    build_area_wise_report,
    build_environmental_performance_report,
    save_report_to_file,
)
from storage import (
    load_collections_csv,
    load_recycling_json,
    save_collections_csv,
    save_recycling_json,
)


def prompt_float(message: str, allow_empty: bool = False):
    """Prompt user for a positive float value."""
    while True:
        raw = input(message).strip()
        if allow_empty and raw == "":
            return None
        try:
            val = float(raw)
            if val <= 0:
                print("Value must be greater than 0.")
                continue
            return val
        except ValueError:
            print("Invalid number. Please enter a numeric value.")


def prompt_date(message: str, allow_empty: bool = False) -> str:
    """Prompt user for a date in YYYY-MM-DD format (defaults to today if blank when not allow_empty)."""
    while True:
        raw = input(message).strip()
        if raw == "":
            if allow_empty:
                return ""
            return datetime.now().strftime("%Y-%m-%d")
        try:
            datetime.strptime(raw, "%Y-%m-%d")
            return raw
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD.")


def prompt_choice(
    label: str, options: List[str], allow_empty: bool = False
) -> str:
    """Prompt user to pick an option by number or name."""
    print(f"{label}:")
    for idx, opt in enumerate(options, start=1):
        print(f"  {idx}. {opt}")
    while True:
        raw = input("Select option (number or name): ").strip()
        if allow_empty and raw == "":
            return ""
        if raw.isdigit():
            idx = int(raw)
            if 1 <= idx <= len(options):
                return options[idx - 1]
        for opt in options:
            if opt.lower() == raw.lower():
                return opt
        print("Invalid selection. Try again.")


def collection_menu(records: List[Dict]) -> None:
    """Submenu A: Waste Collection Management."""
    while True:
        print("\n--- A. Waste Collection Management ---")
        print("1. Add collection record")
        print("2. Display all collection records")
        print("3. Search records by ID or area")
        print("4. Update collection details")
        print("5. Identify areas with pending waste collection")
        print("6. Display waste-type-wise collection details")
        print("0. Back to main menu")

        choice = input("Enter choice: ").strip()
        if choice == "1":
            try:
                rid = input("Record ID (e.g. C001): ").strip()
                area = input("Area Name: ").strip()
                wtype = prompt_choice("Waste Type", WASTE_TYPES)
                qty = prompt_float("Quantity (kg): ")
                cdate = prompt_date("Collection Date (YYYY-MM-DD, blank=today): ")
                status = prompt_choice("Status", VALID_STATUSES)
                rec = add_collection_record(records, rid, area, wtype, qty, cdate, status)
                print(f"Added collection record: {rec['record_id']}")
            except ValueError as err:
                print(f"Error: {err}")
        elif choice == "2":
            print("\n" + format_records_table(records))
        elif choice == "3":
            query = input("Enter Record ID or Area Name to search: ").strip()
            matches = search_records(records, query)
            print("\n" + format_records_table(matches))
        elif choice == "4":
            rid = input("Enter Record ID to update: ").strip()
            print("Leave blank to keep existing value.")
            area = input("New Area Name: ").strip() or None
            wtype = prompt_choice("New Waste Type", WASTE_TYPES, allow_empty=True) or None
            qty = prompt_float("New Quantity (kg): ", allow_empty=True)
            cdate = prompt_date("New Collection Date (YYYY-MM-DD): ", allow_empty=True) or None
            status = prompt_choice("New Status", VALID_STATUSES, allow_empty=True) or None
            try:
                updated = update_collection_record(
                    records, rid, area, wtype, qty, cdate, status
                )
                print(f"Updated record: {updated['record_id']}")
            except ValueError as err:
                print(f"Error: {err}")
        elif choice == "5":
            pending = get_pending_areas(records)
            if not pending:
                print("\nNo areas with pending waste collection.")
            else:
                print("\nAreas with Pending Waste Collection:")
                for area, recs in sorted(pending.items()):
                    total_qty = sum(r["quantity"] for r in recs)
                    ids = ", ".join(r["record_id"] for r in recs)
                    print(f"  - {area}: {len(recs)} pending ({total_qty:.2f} kg) [IDs: {ids}]")
        elif choice == "6":
            summary = get_waste_type_summary(records)
            if not summary:
                print("\nNo collection records available.")
            else:
                print("\nWaste-Type-Wise Collection Details:")
                for wtype, info in sorted(summary.items()):
                    print(
                        f"  - {wtype:<16}: {info['count']} record(s), {info['total_quantity']:.2f} kg"
                    )
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


def recycling_menu(records: List[Dict], transactions: List[Dict]) -> None:
    """Submenu B: Recycling Management."""
    while True:
        print("\n--- B. Recycling Management ---")
        print("1. Record recyclable materials")
        print("2. Display all recycling records (classified)")
        print("3. Calculate recyclable waste quantity")
        print("4. Update recycling records")
        print("5. Identify areas generating maximum waste")
        print("6. Calculate recycling percentage")
        print("0. Back to main menu")

        choice = input("Enter choice: ").strip()
        if choice == "1":
            try:
                rid = input("Recycling ID (e.g. R001): ").strip()
                area = input("Area Name: ").strip()
                cat = prompt_choice("Waste Classification", RECYCLABLE_CATEGORIES)
                qty = prompt_float("Quantity (kg): ")
                rdate = prompt_date("Date (YYYY-MM-DD, blank=today): ")
                tx = add_recycling_record(transactions, rid, area, cat, qty, rdate)
                print(f"Added recycling record: {tx['recycling_id']} ({tx['category']})")
            except ValueError as err:
                print(f"Error: {err}")
        elif choice == "2":
            print("\n" + format_recycling_table(transactions))
        elif choice == "3":
            total, breakdown = calculate_recyclable_quantity(transactions)
            print(f"\nTotal Recyclable Waste Recorded: {total:.2f} kg")
            for cat, qty in breakdown.items():
                print(f"  - {cat:<10}: {qty:.2f} kg")
        elif choice == "4":
            rid = input("Enter Recycling ID to update: ").strip()
            print("Leave blank to keep existing value.")
            area = input("New Area Name: ").strip() or None
            cat = (
                prompt_choice(
                    "New Classification", RECYCLABLE_CATEGORIES, allow_empty=True
                )
                or None
            )
            qty = prompt_float("New Quantity (kg): ", allow_empty=True)
            rdate = prompt_date("New Date (YYYY-MM-DD): ", allow_empty=True) or None
            try:
                updated = update_recycling_record(
                    transactions, rid, area, cat, qty, rdate
                )
                print(f"Updated recycling record: {updated['recycling_id']}")
            except ValueError as err:
                print(f"Error: {err}")
        elif choice == "5":
            areas, max_qty = get_max_waste_areas(records)
            if not areas:
                print("\nNo collection records available.")
            else:
                print(
                    f"\nArea(s) Generating Maximum Waste ({max_qty:.2f} kg): {', '.join(areas)}"
                )
        elif choice == "6":
            pct = calculate_recycling_percentage(records, transactions)
            print(f"\nOverall Recycling Percentage: {pct:.2f}%")
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


def analytics_menu(records: List[Dict], transactions: List[Dict]) -> None:
    """Submenu C: Environmental Analytics."""
    while True:
        print("\n--- C. Environmental Analytics ---")
        print("1. Display top 3 waste-generating areas")
        print("2. Calculate total waste collected")
        print("3. Identify most common waste category")
        print("4. Calculate average waste generated per area")
        print("5. Display recyclable vs non-recyclable waste")
        print("6. Identify areas with low recycling rates")
        print("0. Back to main menu")

        choice = input("Enter choice: ").strip()
        if choice == "1":
            top3 = get_top_waste_areas(records, 3)
            if not top3:
                print("\nNo collection records available.")
            else:
                print("\nTop 3 Waste-Generating Areas:")
                for idx, (area, qty) in enumerate(top3, start=1):
                    print(f"  {idx}. {area}: {qty:.2f} kg")
        elif choice == "2":
            total = get_total_waste_collected(records)
            print(f"\nTotal Waste Collected: {total:.2f} kg ({len(records)} records)")
        elif choice == "3":
            cat, cnt, qty = get_most_common_waste_category(records)
            if cnt == 0:
                print("\nNo collection records available.")
            else:
                print(
                    f"\nMost Common Waste Category: {cat} ({cnt} records, {qty:.2f} kg)"
                )
        elif choice == "4":
            avg = get_average_waste_per_area(records)
            print(f"\nAverage Waste Generated per Area: {avg:.2f} kg")
        elif choice == "5":
            comp = get_recyclable_vs_non_recyclable(records, transactions)
            print("\nRecyclable vs Non-Recyclable Waste:")
            print(f"  Total Collected                     : {comp['total_collected']:.2f} kg")
            print(f"  Collected in Recyclable Categories  : {comp['collected_recyclable_types']:.2f} kg")
            print(f"  Collected as Non-Recyclable         : {comp['collected_non_recyclable_types']:.2f} kg")
            print(f"  Actually Recycled (Transactions)    : {comp['actual_recycled']:.2f} kg")
            print(f"  Unrecycled / Remaining Waste        : {comp['unrecycled_remainder']:.2f} kg")
        elif choice == "6":
            raw_thresh = input("Low recycling rate threshold % (default 30): ").strip()
            threshold = 30.0
            if raw_thresh:
                try:
                    threshold = float(raw_thresh)
                except ValueError:
                    print("Invalid threshold, using 30%.")
            low_areas = get_low_recycling_areas(records, transactions, threshold)
            if not low_areas:
                print(f"\nNo areas below {threshold:.1f}% recycling rate.")
            else:
                print(f"\nAreas with Recycling Rate < {threshold:.1f}%:")
                for area, col, rec, rate in low_areas:
                    print(
                        f"  - {area}: {rate:.2f}% (Recycled {rec:.2f} kg / Collected {col:.2f} kg)"
                    )
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


def reports_menu(records: List[Dict], transactions: List[Dict]) -> None:
    """Submenu D: Reports and Data Management."""
    while True:
        print("\n--- D. Reports and Data Management ---")
        print("1. Save collection records to CSV")
        print("2. Store recycling transactions in JSON")
        print("3. Load previous records (CSV & JSON)")
        print("4. Generate area-wise waste report")
        print("5. Generate environmental performance report")
        print("0. Back to main menu")

        choice = input("Enter choice: ").strip()
        if choice == "1":
            path = save_collections_csv(records)
            print(f"Saved {len(records)} collection record(s) to {path}")
        elif choice == "2":
            path = save_recycling_json(transactions)
            print(f"Saved {len(transactions)} recycling transaction(s) to {path}")
        elif choice == "3":
            loaded_c = load_collections_csv()
            loaded_r = load_recycling_json()
            records.clear()
            records.extend(loaded_c)
            transactions.clear()
            transactions.extend(loaded_r)
            print(
                f"Loaded {len(records)} collection record(s) and {len(transactions)} recycling transaction(s)."
            )
        elif choice == "4":
            report = build_area_wise_report(records, transactions)
            print("\n" + report)
            save_opt = input("Save report to file? (y/N): ").strip().lower()
            if save_opt == "y":
                path = save_report_to_file(report, "area_waste_report.txt")
                print(f"Report saved to {path}")
        elif choice == "5":
            report = build_environmental_performance_report(records, transactions)
            print("\n" + report)
            save_opt = input("Save report to file? (y/N): ").strip().lower()
            if save_opt == "y":
                path = save_report_to_file(report, "environmental_performance_report.txt")
                print(f"Report saved to {path}")
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


def main() -> None:
    """Run the interactive Waste Management CLI."""
    records = load_collections_csv()
    transactions = load_recycling_json()
    print("Waste Collection & Recycling Management CLI")
    print(
        f"Loaded {len(records)} collection record(s) and {len(transactions)} recycling transaction(s)."
    )

    while True:
        print("\n=== MAIN MENU ===")
        print("1. Collection Management (A)")
        print("2. Recycling Management (B)")
        print("3. Environmental Analytics (C)")
        print("4. Reports & Data Management (D)")
        print("0. Save & Exit")

        choice = input("Enter choice: ").strip()
        if choice == "1":
            collection_menu(records)
        elif choice == "2":
            recycling_menu(records, transactions)
        elif choice == "3":
            analytics_menu(records, transactions)
        elif choice == "4":
            reports_menu(records, transactions)
        elif choice == "0":
            c_path = save_collections_csv(records)
            r_path = save_recycling_json(transactions)
            print(f"Saved data to {c_path} and {r_path}. Goodbye!")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()
