import json
import unittest
from copy import deepcopy
from pathlib import Path

from notebooks.cartography_data import analyze_samples


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = json.loads((ROOT / "integrations/rustgis/catchments.geojson").read_text(encoding="utf-8"))
SAMPLES = (ROOT / "notebooks/samples.csv").read_text(encoding="utf-8")
HEADER = "sample_id,catchment_id,sample_date,nitrate_mg_n_l,qc_status\n"


class SampleAnalysisTests(unittest.TestCase):
    def test_default_rebuilds_all_four_catchments_and_audits_raw_rows(self):
        source = deepcopy(FIXTURE)
        for feature in source["features"]:
            for key in ("n_valid", "n_high", "share_pct", "map_class"):
                del feature["properties"][key]
        unchanged = deepcopy(source)
        layer, audit = analyze_samples(source, SAMPLES)
        self.assertEqual(layer, FIXTURE)
        self.assertEqual(source, unchanged)
        self.assertEqual((audit["input_rows"], audit["accepted_rows"], audit["excluded_rows"]),
                         (24, 21, 3))
        expected = {"A11": "outside_period", "A05": "duplicate_sample_id", "S01": "qc_rejected"}
        self.assertEqual(audit["exclusion_counts"], dict.fromkeys(expected.values(), 1))
        self.assertEqual({e["sample_id"]: e["reason"] for e in audit["exclusions"]}, expected)
        for item in audit["exclusions"]:
            raw = SAMPLES.splitlines()[item["line"] - 1].split(",")
            self.assertEqual(raw[:2], [item["sample_id"], item["catchment_id"]])

    def test_minimum_sample_count_and_class_endpoints(self):
        cases = [
            (0, 0, None, "No valid samples"),
            (4, 4, None, "1–4 valid samples"),
            (5, 0, 0, "0 to <25%"),
            (8, 2, 25, "25 to <50%"),
            (8, 4, 50, "50 to <75%"),
            (8, 6, 75, "75 to 100%"),
            (5, 5, 100, "75 to 100%"),
        ]
        for count, high, share, label in cases:
            with self.subTest(count=count, high=high):
                rows = [f"S{i},TW-01,2026-05-31,{2 if i < high else 1},pass" for i in range(count)]
                layer, _ = analyze_samples(FIXTURE, HEADER + "\n".join(rows))
                props = layer["features"][0]["properties"]
                self.assertEqual((props["n_valid"], props["n_high"]), (count, high))
                self.assertEqual((props["share_pct"], props["map_class"]), (share, label))

    def test_threshold_change_updates_counts_classes_and_measure(self):
        layer, audit = analyze_samples(FIXTURE, SAMPLES, threshold=3.0)
        props = [feature["properties"] for feature in layer["features"]]
        self.assertEqual([p["n_high"] for p in props], [1, 0, 0, 0])
        self.assertEqual([p["share_pct"] for p in props], [10, 0, None, None])
        self.assertEqual(props[0]["map_class"], "0 to <25%")
        self.assertEqual(audit["threshold_mg_n_l"], 3)
        self.assertEqual(layer["fixture"]["measure"], FIXTURE["fixture"]["measure"].replace(
            "2 mg N/L", "3 mg N/L"))

    def test_conflicting_ids_are_excluded_in_either_order(self):
        rows = [
            "A,TW-01,2026-03-01,2,pass",
            "A,TW-01,2026-03-01,2,pass",
            "B,TW-01,2026-03-01,3,pass",
            "B,TW-02,2026-03-01,1,pass",
        ]
        for order in (rows, rows[::-1]):
            layer, audit = analyze_samples(FIXTURE, HEADER + "\n".join(order))
            self.assertEqual(audit["exclusion_counts"], {"duplicate_sample_id": 1, "conflicting_sample_id": 2})
            self.assertEqual([f["properties"]["n_valid"] for f in layer["features"]], [1, 0, 0, 0])
