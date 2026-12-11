"""Optional integration on locally downloaded evidence; never fetches anything.

MM_QUALITY_EVIDENCE points to the documented 2026-12-04 replay/evidence directory.
Raw bookmaker archives are intentionally not committed to this public repository.
"""
from collections import defaultdict
import json
import math
import os
from pathlib import Path
import unittest

from github_models.quality_audit import stamp


@unittest.skipUnless(os.environ.get("MM_QUALITY_EVIDENCE"), "requires existing private real evidence")
class RealEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(os.environ["MM_QUALITY_EVIDENCE"])
        cls.replay = json.loads((cls.root / "replay.json").read_text())
        cls.quality = json.loads((cls.root / "QUALITY_AUDIT.json").read_text())

    def test_independent_decimal_oracle_all_settlements_and_metrics(self):
        from tools.mm_quality_verify import verify
        result=verify(self.quality)
        self.assertEqual(result["settlements_checked"],14159)
        self.assertEqual(result["metric_tables_checked"],782)

    def test_exact_parity_with_production_abc_summary(self):
        # Production split audit used archive BEFORE today's freeze, as its manifest states.
        source = self.root / "15816509777/reports/github_models"
        reference = json.loads((source / "filters/AUDIT_2026-12-04.json").read_text())
        handoff = json.loads((source / "split_audit_source.json").read_text())
        excluded = handoff["forecast_day"] + "/" + handoff["source_run"] + ".json"
        unique, groups = {}, defaultdict(list)
        rows = [r for r in self.replay["rows"] if r["variant"] != "SHADOW" and r["archive"] != excluded]
        self.assertEqual(len(rows), reference["forecast_records"])
        for r in rows:
            unique.setdefault((r["variant"], r["fixture_id"], r["market"], r["selection"], r["line"]), r)
        self.assertEqual(len(unique), reference["unique_candidate_records"])
        for r in unique.values():
            for m in ("all", r["market"]):
                groups[r["variant"], m].append(r)
        for expected in reference["summary"]:
            all_rows = groups[expected["variant"], expected["market"]]
            settled = [r for r in all_rows if r["status"] == "settled"]
            n = len(settled)
            self.assertEqual(n, expected["settled"])
            self.assertEqual(len(all_rows), expected["total"])
            self.assertEqual(len({r["fixture_id"] for r in settled}), expected["unique_fixtures"])
            if n:
                self.assertEqual(sum(r["hit"] for r in settled)/n, expected["hit_rate"])
                self.assertEqual(sum((r["probability"]-int(r["hit"]))**2 for r in settled)/n, expected["brier"])
                self.assertEqual(sum(-math.log(max(r["probability"] if r["hit"] else 1-r["probability"], 1e-15))
                                     for r in settled)/n, expected["log_loss"])

    def test_real_report_integrity_and_leakage_guards(self):
        r = self.quality
        self.assertFalse(r["production_promotion"])
        self.assertFalse(r["calibration_experiments"]["historical_independent_validation"])
        self.assertEqual(r["quality_score"]["production_score"], None)
        source_to_native = defaultdict(set)
        for row in r["rows"]:
            self.assertLess(stamp(row["frozen_at_utc"]), stamp(row["kickoff_utc"]))
            if row["status"] == "settled":
                source_to_native[row["source_fixture_id"]].add(row["fixture_id"])
                self.assertTrue(row["source_fixture_id"])
                self.assertGreater(stamp(row["result_completed_at_utc"]), stamp(row["kickoff_utc"]))
            if row["price"] is not None:
                self.assertGreaterEqual(row["price"], 1.2)
                self.assertLess(stamp(row["quote"]["odds_captured_at_utc"]), stamp(row["kickoff_utc"]))
        self.assertTrue(all(len(ids) == 1 for ids in source_to_native.values()))
        historical = r["calibration_experiments"]["historical_rehearsal"]
        ids = [fid for part in historical.values() for fid in part]
        self.assertEqual(len(ids), len(set(ids)))
        all_seen = {x["fixture_id"] for x in self.replay["rows"]}
        self.assertTrue(all_seen <= set(r["calibration_experiments"]["future_holdout"]["excluded_fixture_ids"]))
        for pair in r["paired_comparisons"]:
            self.assertEqual(pair["left_metrics"]["positions"], pair["right_metrics"]["positions"])


if __name__ == "__main__":
    unittest.main()
