import copy
import json
import math
from pathlib import Path
import tempfile
import unittest

from github_models.quality_audit import (attach_quotes, experimental_score, key, metrics,
    normalize, paired, partitions, quote_index, stamp, engine_comparison, holdout_eligible, report)


def row(**kw):
    r = dict(fixture_id="m1", variant="A", market="goals", selection="over", line=2.5, league="Test League",
             probability=.8, frozen_at_utc="2026-11-20T08:00:00Z", kickoff_utc="2026-11-20T19:00:00Z",
             as_of_utc="2026-12-04T07:01:42Z", status="settled", hit=True,
             source_fixture_id="fdco:1", result_completed_at_utc="2026-11-20T21:00:00Z",
             result_published_at_utc="2026-11-21T00:00:00Z", fixture_identity={"home": "h", "away": "a", "league": "Test League", "country_code": "ENG", "league_id": "l1", "home_team_id": "t1", "away_team_id": "t2"},
             resolved_identity={"home": "h", "away": "a"}, archive="1.json", price=None)
    return dict(r, **kw)


def quote(**kw):
    r = row()
    return dict(dict(fixture_id="m1", market="goals", selection="over", line=2.5,
        bookmaker="superbet.pl", price=1.5, p_model=.8, forecast_frozen_at_utc=r["frozen_at_utc"],
        kickoff_utc=r["kickoff_utc"], odds_captured_at_utc="2026-11-20T09:00:00Z",
        source_market_id="1", source_outcome_id="2", settlement_verified=True,
        resolved_identity=r["resolved_identity"], queue_identity=r["fixture_identity"]), **kw)


class QualityAuditTests(unittest.TestCase):
    def test_metrics_known_values(self):
        got = metrics([row(probability=.8, hit=True, price=1.5), row(fixture_id="m2", probability=.6, hit=False, price=2)])
        self.assertAlmostEqual(got["brier"], .2)
        self.assertAlmostEqual(got["hit_rate"], .5)
        self.assertAlmostEqual(got["log_loss"], (-math.log(.8)-math.log(.4))/2)
        self.assertAlmostEqual(got["simulated_roi"], -.25)
        self.assertEqual(got, metrics([row(fixture_id="m2", probability=.6, hit=False, price=2), row(probability=.8, hit=True, price=1.5)]))

    def test_correlated_lines_not_independent(self):
        got = metrics([row(line=i+.5) for i in range(100)])
        self.assertEqual(got["independent_fixtures"], 1)
        self.assertEqual(got["ci95"], {})
        self.assertEqual(got["evidence"], "insufficient_sample")

    def test_missing_prices_and_empty_are_not_zero_returns(self):
        self.assertIsNone(metrics([row()])["simulated_roi"])
        self.assertIsNone(metrics([])["hit_rate"])

    def test_first_time_not_filename_or_best_probability(self):
        later = row(archive="0.json", probability=.99, frozen_at_utc="2026-11-20T10:00:00Z")
        got, health = normalize([later, row(archive="z.json")])
        self.assertEqual(got[0]["probability"], .8)
        self.assertEqual(health["counts"]["duplicate_snapshots_suppressed"], 1)

    def test_conflict_quarantines_all_not_only_last(self):
        for r in [row(hit=False), row(fixture_identity=dict(row()["fixture_identity"], home="other")), row(probability=.7)]:
            with self.subTest(r=r):
                got, health = normalize([row(), r, row()])
                self.assertEqual(got, [])
                self.assertTrue(health["quarantine"])

    def test_same_fixture_conflict_across_variants(self):
        got, _ = normalize([row(), row(variant="B", fixture_identity=dict(row()["fixture_identity"], home="other"))])
        self.assertEqual(got, [])

    def test_chronology_and_nonfinite_guards(self):
        cases = [row(probability=float("nan")), row(frozen_at_utc="2026-11-20T19:00:00Z"),
                 row(frozen_at_utc="2026-11-20T08:00:00"), row(result_published_at_utc="2026-12-05T00:00:00Z"),
                 row(result_completed_at_utc="2026-11-20T18:00:00Z"), row(hit=1), row(source_fixture_id=None)]
        for r in cases:
            self.assertEqual(normalize([r])[0], [])

    def test_equal_instants_with_offset(self):
        self.assertEqual(stamp("2026-11-20T09:00:00+01:00"), stamp("2026-11-20T08:00:00Z"))

    def test_first_exact_quote_not_best_later_price(self):
        rows = [row()]
        attach_quotes(rows, {key(rows[0]): [quote(price=2, odds_captured_at_utc="2026-11-20T10:00:00Z"), quote()]}, {})
        self.assertEqual(rows[0]["price"], 1.5)

    def test_same_timestamp_ambiguous_price(self):
        rows = [row()]
        attach_quotes(rows, {key(rows[0]): [quote(), quote(price=2)]}, {})
        self.assertIsNone(rows[0]["price"])
        self.assertEqual(rows[0]["quote_status"], "ambiguous_first_quote")

    def test_quote_rejects_wrong_freeze_line_source_p_or_time(self):
        cases = [quote(forecast_frozen_at_utc="2026-11-20T07:00:00Z"), quote(p_model=.7),
                 quote(odds_captured_at_utc="2026-11-20T19:00:00Z"), quote(price=1.1),
                 quote(source_outcome_id=None), quote(queue_identity={}), quote(resolved_identity={}),
                 quote(odds_captured_at_utc="2026-11-20T07:00:00Z")]
        for q in cases:
            rows = [row()]
            attach_quotes(rows, {key(rows[0]): [q]}, {})
            self.assertIsNone(rows[0]["price"])

    def test_pending_not_turned_into_loss(self):
        r = row(status="pending", hit=None)
        got, _ = normalize([r])
        self.assertEqual(got[0]["status"], "pending")
        self.assertIsNone(got[0]["hit"])

    def test_same_sample_only_shared_market_side_line_freeze(self):
        comparisons = paired([row(), row(variant="B"), row(variant="C", line=3.5), row(variant="SHADOW", market="btts")])
        self.assertEqual(comparisons[0]["same_exact_forecasts"], 1)
        self.assertEqual(comparisons[1]["same_exact_forecasts"], 0)
        self.assertEqual(comparisons[2]["status"], "no_common_market_selection_freeze")

    def test_elo_dc_identical_has_zero_paired_difference(self):
        got = engine_comparison([row(fixture_id=str(i), model_probabilities={"elo": .8, "dixon_coles": .8}) for i in range(5)])
        self.assertEqual(got["paired_difference_ci95"]["brier_elo_minus_dc"], [0, 0])

    def test_partition_whole_days_whole_fixtures_no_overlap(self):
        rows = [row(fixture_id=str(i), kickoff_utc=f"2026-11-{i+10:02}T19:00:00Z") for i in range(10)]
        got = partitions(rows+copy.deepcopy(rows), "2026-12-05T00:00:00+01:00")
        sets = [set(v) for v in got["historical_rehearsal"].values()]
        self.assertEqual(sum(map(len, sets)), 10)
        self.assertFalse(sets[0] & sets[1] or sets[1] & sets[2] or sets[0] & sets[2])
        self.assertFalse(got["historical_independent_validation"])
        self.assertEqual(got["future_holdout"]["independent_settled_fixtures"], 0)
        with self.assertRaises(ValueError):
            partitions(rows, "2026-12-03T00:00:00Z")

    def test_score_is_not_probability_and_never_opens_top(self):
        args = dict(probability=.8, historical_brier=.2, independent_fixtures=100,
                    completeness=1, agreement=.9, stability=.7,
                    evidence_before="2026-12-01T00:00:00Z", forecast_at="2026-12-02T00:00:00Z")
        got = experimental_score(**args)
        self.assertNotEqual(got["score"], 80)
        self.assertFalse(got["top_eligible"])
        for kw in [dict(historical_brier=None), dict(independent_fixtures=19), dict(stability=float("nan")),
                   dict(evidence_before=args["forecast_at"])]:
            self.assertIsNone(experimental_score(**dict(args, **kw))["score"])

    def test_native_missing_is_not_conflicting_identity(self):
        good, bad = row(), row(fixture_identity={"home": "h", "away": "a"})
        got, health = normalize([good, bad])
        self.assertEqual(len(got), 1)
        self.assertEqual(health["counts"]["missing_native_identity"], 1)

    def test_multiple_native_ids_cannot_inflate_independent_sample(self):
        got, health = normalize([row(), row(fixture_id="other_id_same_game")])
        self.assertEqual(got, [])
        self.assertEqual(health["counts"]["source_finals_with_multiple_native_ids"], 1)
        self.assertEqual(health["counts"]["source_final_shared_by_native_ids"], 2)

    def test_no_line_vendor_zero_and_wrong_numeric_line(self):
        r = row(market="1X2", selection="1", line=None)
        attach_quotes([r], {key(r): [quote(market="1X2", selection="1", line=0)]}, {})
        self.assertEqual(r["price"], 1.5)
        r = row()
        attach_quotes([r], {key(r): [quote(line=3.5)]}, {})
        self.assertIsNone(r["price"])

    def test_unverified_disciplinary_prices_never_get_roi(self):
        r = row(market="cards")
        attach_quotes([r], {key(r): [quote(market="cards")]}, {})
        self.assertIsNone(r["price"])

    def test_prospective_holdout_guards_all_inspected_ids_and_embargo(self):
        plan = partitions([row()], "2026-12-05T00:00:00+01:00", previously_seen=["quarantined"])
        future = row(fixture_id="new", frozen_at_utc="2026-12-05T08:00:00Z", kickoff_utc="2026-12-06T08:00:00Z")
        self.assertTrue(holdout_eligible(future, plan, [], "2026-12-03T08:00:00Z"))
        self.assertFalse(holdout_eligible(future, plan, ["new"], "2026-12-03T08:00:00Z"))
        self.assertFalse(holdout_eligible(dict(future, fixture_id="quarantined"), plan, [], "2026-12-03T08:00:00Z"))
        self.assertFalse(holdout_eligible(future, plan, [], "2026-12-03T08:00:01Z"))
        self.assertFalse(holdout_eligible(dict(future, frozen_at_utc="2026-12-04T22:59:59Z"), plan, [], "2026-12-01T00:00:00Z"))

    def test_report_integration_and_immutable_inputs(self):
        original = [row(), row(variant="B"), row(status="unresolved", fixture_id="missing", hit=None)]
        before = copy.deepcopy(original)
        source = dict(schema="multimodel-quality-replay-v1", rows=original, as_of_utc=row()["as_of_utc"],
                      engine_sha="a"*40, archive_sha="b"*40, history_sha256="c"*64, events_sha256="d"*64, sources=[])
        with tempfile.TemporaryDirectory() as d:
            got = report(source, d, {"schema": "multimodel-priced-shadow-outcomes-v1", "entries": []}, "2026-12-05T00:00:00Z")
        self.assertEqual(original, before)
        self.assertEqual(got["summary"][0]["positions"], 1)
        self.assertEqual(got["data_quality"]["status_counts"]["unresolved"], 1)
        self.assertFalse(got["production_promotion"])
        self.assertFalse(got["quality_score"]["top_eligible"])
        self.assertEqual(got["paired_comparisons"][0]["same_exact_forecasts"], 1)

    def test_shadow_conflicting_settlement_is_a_blocker(self):
        r = row(variant="SHADOW", market="btts", selection="yes", line=None)
        q = quote(market="btts", selection="yes", line=None, status="settled", hit=False,
                  source_fixture_id="fdco:1", market_identity="exact_quote_research_only",
                  official_bookmaker_settlement_verified=False)
        q["frozen_at_utc"] = q.pop("forecast_frozen_at_utc")
        with self.assertRaisesRegex(ValueError, "shadow_quote_outcome_conflict"):
            attach_quotes([r], {}, {"entries": [q]})

    def test_double_chance_overlap_is_not_a_three_way_distribution(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            fixture = dict(row()["fixture_identity"], fixture_id="m1", kickoff_utc=row()["kickoff_utc"])
            (p/"pitch_queue.json").write_text(json.dumps({"fixtures": [fixture]}))
            quotes = [quote(market="double_chance", selection=s, line=None,
                            market_no_vig_probability=1/3) for s in ("1X", "X2", "12")]
            (p/"market_overlay.json").write_text(json.dumps({"comparisons": quotes}))
            index, issues, _ = quote_index(p)
            self.assertEqual(issues["double_chance_probability_sum_not_two"], 1)
            r = row(market="double_chance", selection="1X", line=None)
            attach_quotes([r], index, {})
            self.assertEqual(r["price"], 1.5)
            self.assertEqual(r["market_probability_status"], "blocked_nonexclusive_double_chance_normalization")


if __name__ == "__main__":
    unittest.main()
