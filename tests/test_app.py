"""Unit tests for the Waste Collection & Recycling Management CLI."""

import os
import sys
import tempfile
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
)

from analytics import (
    get_average_waste_per_area,
    get_low_recycling_areas,
    get_most_common_waste_category,
    get_recyclable_vs_non_recyclable,
    get_top_waste_areas,
    get_total_waste_collected,
)
from collection import (
    add_collection_record,
    get_pending_areas,
    get_waste_type_summary,
    search_records,
    update_collection_record,
)
from recycling import (
    add_recycling_record,
    calculate_recyclable_quantity,
    calculate_recycling_percentage,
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


class TestWasteManagementCLI(unittest.TestCase):
    def setUp(self):
        self.records = []
        self.transactions = []
        add_collection_record(
            self.records, "C001", "North Zone", "Plastic", 100.0, "2026-12-01", "Collected"
        )
        add_collection_record(
            self.records, "C002", "North Zone", "Paper", 50.0, "2026-12-02", "Pending"
        )
        add_collection_record(
            self.records, "C003", "South Zone", "Plastic", 200.0, "2026-12-03", "Collected"
        )
        add_collection_record(
            self.records, "C004", "East Zone", "Non-Recyclable", 80.0, "2026-12-04", "Collected"
        )
        add_collection_record(
            self.records, "C005", "West Zone", "Organic", 40.0, "2026-12-05", "Pending"
        )

        add_recycling_record(
            self.transactions, "R001", "North Zone", "Plastic", 60.0, "2026-12-02"
        )
        add_recycling_record(
            self.transactions, "R002", "South Zone", "Paper", 20.0, "2026-12-04"
        )

    def test_collection_search_update_pending_and_summary(self):
        self.assertEqual(len(search_records(self.records, "C001")), 1)
        self.assertEqual(len(search_records(self.records, "north")), 2)

        update_collection_record(self.records, "C002", quantity=60.0, status="Collected")
        self.assertEqual(self.records[1]["quantity"], 60.0)
        self.assertEqual(self.records[1]["status"], "Collected")

        pending = get_pending_areas(self.records)
        self.assertEqual(list(pending.keys()), ["West Zone"])

        summary = get_waste_type_summary(self.records)
        self.assertEqual(summary["Plastic"]["count"], 2)
        self.assertEqual(summary["Plastic"]["total_quantity"], 300.0)

    def test_recycling_operations(self):
        total, breakdown = calculate_recyclable_quantity(self.transactions)
        self.assertEqual(total, 80.0)
        self.assertEqual(breakdown["Plastic"], 60.0)
        self.assertEqual(breakdown["Paper"], 20.0)

        update_recycling_record(self.transactions, "R002", category="Metal", quantity=30.0)
        total2, breakdown2 = calculate_recyclable_quantity(self.transactions)
        self.assertEqual(total2, 90.0)
        self.assertEqual(breakdown2["Metal"], 30.0)

        max_areas, max_qty = get_max_waste_areas(self.records)
        self.assertEqual(max_areas, ["South Zone"])
        self.assertEqual(max_qty, 200.0)

        pct = calculate_recycling_percentage(self.records, self.transactions)
        self.assertAlmostEqual(pct, round((90.0 / 470.0) * 100, 2))

    def test_analytics(self):
        top3 = get_top_waste_areas(self.records, 3)
        self.assertEqual([a for a, _ in top3], ["South Zone", "North Zone", "East Zone"])
        self.assertEqual(get_total_waste_collected(self.records), 470.0)

        cat, cnt, qty = get_most_common_waste_category(self.records)
        self.assertEqual((cat, cnt, qty), ("Plastic", 2, 300.0))

        self.assertEqual(get_average_waste_per_area(self.records), round(470.0 / 4, 2))

        comp = get_recyclable_vs_non_recyclable(self.records, self.transactions)
        self.assertEqual(comp["collected_recyclable_types"], 390.0)
        self.assertEqual(comp["collected_non_recyclable_types"], 80.0)
        self.assertEqual(comp["actual_recycled"], 80.0)
        self.assertEqual(comp["unrecycled_remainder"], 390.0)

        low = get_low_recycling_areas(self.records, self.transactions, threshold_pct=30.0)
        low_names = [item[0] for item in low]
        self.assertIn("South Zone", low_names)
        self.assertIn("East Zone", low_names)
        self.assertNotIn("North Zone", low_names)

    def test_storage_and_reports(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = save_collections_csv(self.records, data_dir=tmpdir)
            json_path = save_recycling_json(self.transactions, data_dir=tmpdir)
            self.assertTrue(os.path.exists(csv_path))
            self.assertTrue(os.path.exists(json_path))

            loaded_c = load_collections_csv(data_dir=tmpdir)
            loaded_r = load_recycling_json(data_dir=tmpdir)
            self.assertEqual(len(loaded_c), len(self.records))
            self.assertEqual(len(loaded_r), len(self.transactions))

            area_rep = build_area_wise_report(loaded_c, loaded_r)
            env_rep = build_environmental_performance_report(loaded_c, loaded_r)
            self.assertIn("AREA-WISE WASTE REPORT", area_rep)
            self.assertIn("ENVIRONMENTAL PERFORMANCE REPORT", env_rep)

            rep_file = save_report_to_file(env_rep, "env.txt", reports_dir=tmpdir)
            self.assertTrue(os.path.exists(rep_file))


if __name__ == "__main__":
    unittest.main()
