"""Read-only MM-06 diagnostics. No fitting, publishing or production scoring."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
import hashlib
import itertools
import json
import math
from pathlib import Path
import random

SCHEMA = "multimodel-quality-audit-v1"


def stamp(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError("naive_timestamp")
    return t.astimezone(timezone.utc)


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def key(row):
    line = row.get("line")
    # Existing approved contract: 1X2/DC have no numeric handicap; vendor 0 = null.
    if row["market"] in ("1X2", "double_chance") and line == 0:
        line = None
    return (row["fixture_id"], row["market"], row["selection"], line)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def normalize(rows):
    """Quarantine all conflicting identities/outcomes, including earlier rows.

    Choose earliest actual freeze timestamp, never filename, probability or odds.
    An unresolved first forecast is not silently replaced by a later forecast.
    """
    groups, identities, outcomes = defaultdict(list), defaultdict(set), defaultdict(set)
    source_to_native = defaultdict(set)
    issues, rejected = Counter(), []
    for r in rows:
        try:
            if not isinstance(r["fixture_id"], str) or not r["fixture_id"].strip():
                raise ValueError("invalid_fixture_id")
            if r["variant"] not in ("A", "B", "C", "SHADOW"):
                raise ValueError("unknown_variant")
            if not finite(r["probability"]) or not 0 <= r["probability"] <= 1:
                raise ValueError("invalid_probability")
            if not stamp(r["frozen_at_utc"]) < stamp(r["kickoff_utc"]):
                raise ValueError("not_prematch")
            if stamp(r["frozen_at_utc"]) > stamp(r["as_of_utc"]):
                raise ValueError("future_freeze")
            if not r.get("fixture_identity") or not r.get("resolved_identity"):
                raise ValueError("missing_identity")
            if any(not r["fixture_identity"].get(k) for k in
                   ("country_code", "league_id", "home_team_id", "away_team_id")):
                raise ValueError("missing_native_identity")
            if r["status"] == "settled":
                if type(r.get("hit")) is not bool or not r.get("source_fixture_id"):
                    raise ValueError("missing_exact_outcome")
                if not (stamp(r["kickoff_utc"]) < stamp(r["result_completed_at_utc"])
                        <= stamp(r["result_published_at_utc"]) <= stamp(r["as_of_utc"])):
                    raise ValueError("outcome_chronology")
                outcomes[key(r)].add((r["hit"], r["source_fixture_id"]))
                source_to_native[r["source_fixture_id"]].add(r["fixture_id"])
            identities[r["fixture_id"]].add(digest([r["fixture_identity"], stamp(r["kickoff_utc"]).isoformat()]))
            groups[(r["variant"], *key(r))].append(r)
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            reason = str(e) if isinstance(e, ValueError) else "incomplete_record"
            issues[reason] += 1
            rejected.append({"fixture_id": r.get("fixture_id"), "reason": reason})
    accepted = []
    aliased = set().union(*(ids for ids in source_to_native.values() if len(ids) > 1))
    issues["source_finals_with_multiple_native_ids"] = sum(len(ids) > 1 for ids in source_to_native.values())
    for k, values in sorted(groups.items(), key=lambda x: repr(x[0])):
        values.sort(key=lambda r: (stamp(r["frozen_at_utc"]), r.get("archive", "")))
        first = values[0]
        reason = None
        if first["fixture_id"] in aliased:
            reason = "source_final_shared_by_native_ids"
        elif len(identities[first["fixture_id"]]) != 1:
            reason = "conflicting_fixture_identity"
        elif len(outcomes[key(first)]) > 1:
            reason = "conflicting_outcome"
        elif len({r["probability"] for r in values
                  if stamp(r["frozen_at_utc"]) == stamp(first["frozen_at_utc"])}) > 1:
            reason = "conflicting_same_freeze_probability"
        if reason:
            issues[reason] += 1
            rejected.append({"identity": list(k), "reason": reason})
            continue
        issues["duplicate_snapshots_suppressed"] += len(values) - 1
        issues["probability_revisions_observed"] += sum(r["probability"] != first["probability"] for r in values[1:])
        accepted.append(dict(first))
    return accepted, {"counts": dict(issues), "quarantine": rejected}


def quote_index(root):
    index, issues, sources = defaultdict(list), Counter(), []
    for path in sorted(Path(root).rglob("market_overlay.json")):
        raw = path.read_bytes()
        data = json.loads(raw)
        sources.append({"path": str(path.relative_to(root)), "sha256": hashlib.sha256(raw).hexdigest()})
        queue_path = path.with_name("pitch_queue.json")
        if not queue_path.is_file():
            issues["missing_quote_queue"] += 1
            continue
        qraw = queue_path.read_bytes()
        sources.append({"path": str(queue_path.relative_to(root)), "sha256": hashlib.sha256(qraw).hexdigest()})
        fixtures = json.loads(qraw)["fixtures"]
        by_id = {str(f["fixture_id"]): f for f in fixtures}
        if len(by_id) != len(fixtures):
            issues["duplicate_quote_fixture"] += 1
            continue
        dc_groups = defaultdict(list)
        for r in data.get("comparisons", []):
            if r.get("market") == "double_chance" and finite(r.get("market_no_vig_probability")):
                issues["nonexclusive_double_chance_benchmark_blocked"] += 1
                dc_groups[(r["fixture_id"], r.get("forecast_frozen_at_utc"), r.get("odds_captured_at_utc"))].append(r)
        for group in dc_groups.values():
            if len(group) == 3 and {r["selection"] for r in group} == {"1X", "X2", "12"}:
                issues["complete_double_chance_groups"] += 1
                # Each 1X2 outcome occurs in TWO double chances. Fair DC probabilities sum to 2.
                if abs(sum(r["market_no_vig_probability"] for r in group) - 2) > 1e-5:
                    issues["double_chance_probability_sum_not_two"] += 1
        for r in data.get("comparisons", []):
            r = dict(r, quote_archive=str(path.parent.name))
            f = by_id.get(str(r.get("fixture_id")))
            if not f or f.get("kickoff_utc") != r.get("kickoff_utc"):
                issues["quote_queue_identity_mismatch"] += 1
                continue
            r["queue_identity"] = {k: f.get(k) for k in
                ("home", "away", "league", "country_code", "league_id", "home_team_id", "away_team_id")}
            index[key(r)].append(r)
    return index, dict(issues), sources


def attach_quotes(rows, index, priced_shadow):
    shadow = defaultdict(list)
    for r in priced_shadow.get("entries", []):
        shadow[key(r)].append(r)
    for row in rows:
        row.update(price=None, quote_status="missing_exact_frozen_quote", official_payout_verified=False)
        row["market_probability_status"] = ("blocked_nonexclusive_double_chance_normalization"
            if row["market"] == "double_chance" else "not_used_as_validated_baseline")
        valid = []
        for q in (shadow if row["variant"] == "SHADOW" else index).get(key(row), []):
            try:
                freeze = q.get("forecast_frozen_at_utc", q.get("frozen_at_utc"))
                if (key(q) != key(row) or row["market"] not in ("1X2", "double_chance", "goals", "corners", "btts", "handicap")
                    or q.get("bookmaker") != "superbet.pl" or not finite(q.get("price")) or q["price"] < 1.2
                    or not finite(q.get("p_model")) or abs(q["p_model"]-row["probability"]) > 1e-5
                    or not q.get("source_market_id") or not q.get("source_outcome_id")
                    or stamp(freeze) != stamp(row["frozen_at_utc"])
                    or stamp(q["kickoff_utc"]) != stamp(row["kickoff_utc"])
                    or not stamp(freeze) <= stamp(q["odds_captured_at_utc"]) < stamp(row["kickoff_utc"])
                    or stamp(q["odds_captured_at_utc"]) > stamp(row["as_of_utc"])
                    or q.get("resolved_identity") != row.get("resolved_identity")):
                    continue
                if row["variant"] == "SHADOW":
                    if (q.get("market_identity") != "exact_quote_research_only"
                        or q.get("official_bookmaker_settlement_verified") is not False):
                        continue
                    if q.get("status") == "settled" and row.get("status") == "settled" and (
                        q.get("hit") != row["hit"] or q.get("source_fixture_id") != row["source_fixture_id"]):
                        raise ValueError("shadow_quote_outcome_conflict")
                elif q.get("queue_identity") != row["fixture_identity"] or not q.get("settlement_verified"):
                    continue
                valid.append(q)
            except (KeyError, TypeError, AttributeError):
                continue
            except ValueError as exc:
                if str(exc) == "shadow_quote_outcome_conflict":
                    raise
                continue
        if not valid:
            continue
        valid.sort(key=lambda q: stamp(q["odds_captured_at_utc"]))
        first = valid[0]
        tied = [q for q in valid if stamp(q["odds_captured_at_utc"]) == stamp(first["odds_captured_at_utc"])]
        if len({(q["price"], q["source_market_id"], q["source_outcome_id"]) for q in tied}) > 1:
            row["quote_status"] = "ambiguous_first_quote"
            continue
        row.update(price=first["price"], quote_status="exact_frozen_research_quote",
                   quote={k: first.get(k) for k in ("odds_captured_at_utc", "source_market_id",
                          "source_outcome_id", "odds_fixture_id", "quote_archive")})


def metric_vector(r):
    p, y = r["probability"], int(r["hit"])
    price = r.get("price")
    return [1, y, (p-y)**2, -math.log(max(p if y else 1-p, 1e-15)), p,
            1 if price is not None else 0, price*y-1 if price is not None else 0]


def estimates(v):
    n, y, brier, loss, p, nq, ret = v
    return {"hit_rate": y/n, "brier": brier/n, "log_loss": loss/n,
            "mean_probability": p/n, "overconfidence_gap": (p-y)/n,
            "simulated_roi": ret/nq if nq else None}


def metrics(rows, *, resamples=400):
    clusters = defaultdict(lambda: [0.0]*7)
    for r in rows:
        for i, x in enumerate(metric_vector(r)):
            clusters[r["fixture_id"]][i] += x
    vectors = [clusters[k] for k in sorted(clusters)]
    if not vectors:
        return {"positions": 0, "independent_fixtures": 0, "priced_positions": 0,
                "hit_rate": None, "brier": None, "log_loss": None, "mean_probability": None,
                "overconfidence_gap": None, "simulated_roi": None, "ci95": {}, "evidence": "no_data"}
    total = [sum(v[i] for v in vectors) for i in range(7)]
    result = {"positions": int(total[0]), "independent_fixtures": len(vectors),
              "priced_positions": int(total[5]), "priced_fixtures": len({r["fixture_id"] for r in rows if r.get("price") is not None}),
              **estimates(total), "ci95": {}, "evidence": "exploratory" if len(vectors) >= 20 else "insufficient_sample"}
    result["constant_0_5_baseline"] = {"brier": .25, "log_loss": math.log(2),
                                      "note": "reference_only_not_a_market_fair_probability"}
    if len(vectors) >= 2 and resamples:
        rng = random.Random(20261204)
        samples = defaultdict(list)
        for _ in range(resamples):
            draw = [vectors[rng.randrange(len(vectors))] for _ in vectors]
            for k, v in estimates([sum(r[i] for r in draw) for i in range(7)]).items():
                if v is not None:
                    samples[k].append(v)
        for k, v in samples.items():
            # ROI needs at least two independently priced fixtures and enough valid resamples.
            if len(v) < .95*resamples or (k == "simulated_roi" and result["priced_fixtures"] < 2):
                continue
            v.sort()
            result["ci95"][k] = [v[int(.025*(len(v)-1))], v[math.ceil(.975*(len(v)-1))]]
    return result


def band(p):
    return "<0.50" if p < .5 else "0.50–0.70" if p < .7 else "0.70–0.80" if p < .8 else "0.80–0.90" if p < .9 else "0.90–1.00"


def odds_band(p):
    return "missing" if p is None else "1.20–1.50" if p < 1.5 else "1.50–2.00" if p < 2 else "2.00–3.00" if p < 3 else "3.00+"


def paired(rows):
    by_variant = defaultdict(dict)
    for r in rows:
        by_variant[r["variant"]][(*key(r), stamp(r["frozen_at_utc"]).isoformat())] = r
    out = []
    for a, b in itertools.combinations(("A", "B", "C", "SHADOW"), 2):
        shared = sorted(by_variant[a].keys() & by_variant[b].keys(), key=repr)
        left, right = ([by_variant[v][k] for k in shared] for v in (a, b))
        out.append({"left": a, "right": b, "same_exact_forecasts": len(shared),
                    "status": "paired" if shared else "no_common_market_selection_freeze",
                    "left_metrics": metrics(left), "right_metrics": metrics(right),
                    "cohort_sha256": digest(shared)})
    return out


def engine_comparison(rows):
    """Paired Elo/DC comparison on the same A-selected forecasts, with selection bias explicit."""
    left, right, diffs = [], [], defaultdict(list)
    for r in rows:
        probs = r.get("model_probabilities", {})
        if r["variant"] != "A" or set(probs) != {"elo", "dixon_coles"}:
            continue
        a, b = (dict(r, probability=probs[k]) for k in ("elo", "dixon_coles"))
        left.append(a)
        right.append(b)
        va, vb = metric_vector(a), metric_vector(b)
        diffs[r["fixture_id"]].append((va[2]-vb[2], va[3]-vb[3]))
    intervals = {}
    if len(diffs) >= 2:
        clusters = [diffs[k] for k in sorted(diffs)]
        rng = random.Random(20261204)
        draws = [[], []]
        for _ in range(400):
            sample = [v for _ in clusters for v in clusters[rng.randrange(len(clusters))]]
            for j in (0, 1):
                draws[j].append(sum(v[j] for v in sample)/len(sample))
        for name, values in zip(("brier_elo_minus_dc", "log_loss_elo_minus_dc"), draws):
            values.sort()
            intervals[name] = [values[9], values[390]]
    return {"cohort": "same_exact_A_accepted_forecasts_only; selection_bias_not_all_model_outputs",
            "elo": metrics(left), "dixon_coles": metrics(right), "paired_difference_ci95": intervals}


def partitions(rows, cutoff, previously_seen=(), *, registered_baseline=None):
    """Historical rehearsal only; observed outcomes cannot become a fresh holdout."""
    settled = [r for r in rows if r["status"] == "settled"]
    day_ids = defaultdict(set)
    for r in settled:
        day_ids[stamp(r["kickoff_utc"]).date().isoformat()].add(r["fixture_id"])
    days = sorted(day_ids)
    a, b = int(len(days)*.6), int(len(days)*.8)
    split = {name: sorted(set().union(*(day_ids[d] for d in subset))) if subset else []
             for name, subset in (("train", days[:a]), ("validation", days[a:b]), ("test", days[b:]))}
    seen = sorted({r["fixture_id"] for r in rows} | set(previously_seen))
    if registered_baseline is not None:
        from github_models.quality_holdout import BASELINE_SHA, START
        if (registered_baseline != BASELINE_SHA or stamp(cutoff) != stamp(START)
                or any(stamp(r["frozen_at_utc"]) >= stamp(START) for r in rows)):
            raise ValueError("unregistered_or_future_holdout_in_report")
    elif stamp(cutoff) <= max((stamp(r["as_of_utc"]) for r in rows), default=stamp(cutoff)):
        raise ValueError("holdout_must_start_after_observation")
    return {"historical_rehearsal": split, "historical_independent_validation": False,
            "reason": "outcomes_already_inspected; current_source_publication_times_are_not_historical_availability",
            "future_holdout": {"not_before_utc": stamp(cutoff).isoformat(), "excluded_fixture_ids": seen,
                "excluded_ids_sha256": digest(seen), "unit": "whole_fixture_all_models_markets",
                "requirements": ["unseen_fixture_id", "forecast_frozen_after_registration", "kickoff_after_registration",
                    "fit_results_published_before_each_forecast", "48h_train_validation_embargo", "locked_features_and_single_final_evaluation"],
                "independent_settled_fixtures": 0, "status": "reserved_not_observed"},
            "calibration_authorized": False, "production_parameters_changed": False}


def holdout_eligible(row, plan, training_fixture_ids, last_training_result_published):
    """Guard for a future experiment; does not fit, evaluate or promote a model."""
    holdout = plan["future_holdout"]
    if row["fixture_id"] in set(holdout["excluded_fixture_ids"]) | set(training_fixture_ids):
        return False
    freeze, kickoff = stamp(row["frozen_at_utc"]), stamp(row["kickoff_utc"])
    return (stamp(holdout["not_before_utc"]) <= freeze < kickoff
            and stamp(last_training_result_published) + timedelta(hours=48) <= freeze)


def report(replay, odds_root, shadow, holdout_start, *, registered_baseline=None, baseline_exclusions=()):
    if replay.get("schema") != "multimodel-quality-replay-v1" or shadow.get("schema") != "multimodel-priced-shadow-outcomes-v1":
        raise ValueError("unsupported_quality_source_schema")
    if registered_baseline is not None and replay.get("archive_sha") != registered_baseline:
        raise ValueError("registered_archive_mismatch")
    rows, quality = normalize(replay["rows"])
    index, quote_issues, quote_sources = quote_index(odds_root)
    attach_quotes(rows, index, shadow)
    settled = [r for r in rows if r["status"] == "settled"]
    groups = defaultdict(list)
    dimensions = {"market": lambda r: r["market"], "league": lambda r: r["league"],
                  "line": lambda r: [r["market"], r["selection"], r["line"]],
                  "probability_band": lambda r: band(r["probability"]),
                  "market_probability_band": lambda r: [r["market"], band(r["probability"])],
                  "market_league": lambda r: [r["market"], r["league"]],
                  "odds_band": lambda r: odds_band(r.get("price")),
                  "kickoff_day": lambda r: stamp(r["kickoff_utc"]).date().isoformat()}
    for r in settled:
        for dimension, fn in dimensions.items():
            groups[(r["variant"], dimension, json.dumps(fn(r), ensure_ascii=False))].append(r)
    high = [r for r in settled if r["probability"] >= .8 and not r["hit"]]
    return {"schema": SCHEMA, "as_of_utc": replay["as_of_utc"],
            "method": {"weighting": "one_unit_per_selection; correlated_lines_clustered_by_fixture",
                "intervals": "deterministic_fixture_cluster_percentile_bootstrap_400_resamples_95pct",
                "multiple_comparisons": "exploratory_no_significance_claims",
                "roi": "exact_first_same_freeze_price_at_least_1.20; before_fees_tax; not_official_payout",
                "variants": "A/B/C are nested thresholds, not independent predictive engines; SHADOW has different markets",
                "abc_selection_origin": "current_approved_filter_replayed_on_frozen_probabilities; historical_filter_version_not_proven",
                "market_baseline": "no_vig_blends_not_imported; double_chance_has_overlapping_outcomes_and_must_not_sum_to_one",
                "shadow_hit_rate": "both_complementary_sides_included; 50pct_is_structural_not_predictive_skill",
                "disciplinary_units": "cards=source_yellow_cards; fouls=source_HF_AF; neither_is_verified_bookmaker_settlement"},
            "sources": {k: replay[k] for k in ("engine_sha", "archive_sha", "history_sha256", "events_sha256", "sources")},
            "quote_sources": quote_sources, "data_quality": {**quality, "quote_issues": quote_issues,
                "input_rows": len(replay["rows"]), "unique_rows": len(rows),
                "status_counts": dict(Counter(r["status"] for r in rows)),
                "quote_counts": dict(Counter(r["quote_status"] for r in rows)),
                "unresolved_reasons": dict(Counter(r.get("reason", r["status"]) for r in rows if r["status"] != "settled")),
                "training_lineage": "not_fully_observable_from_frozen_prediction_archives"},
            "summary": [{"variant": v, **metrics([r for r in settled if r["variant"] == v])} for v in ("A", "B", "C", "SHADOW")],
            "slices": [{"variant": v, "dimension": d, "value": json.loads(k), **metrics(g)}
                       for (v, d, k), g in sorted(groups.items())],
            "paired_comparisons": paired(settled),
            "engine_comparison": engine_comparison(settled),
            "errors": {"high_probability_losses": high, "threshold": .8,
                "model_disagreement": [{"identity": list(key(r)), "frozen_at_utc": r["frozen_at_utc"],
                     "spread": max(r["model_probabilities"].values())-min(r["model_probabilities"].values())}
                     for r in settled if r["variant"] == "A" and len(r.get("model_probabilities", {})) > 1],
                "interpretation": "source_gaps_separate_from_forecast_errors; no_model_bug_inferred_from_a_loss"},
            "calibration_experiments": partitions(rows, holdout_start,
                set(baseline_exclusions) | {r["fixture_id"] for r in replay["rows"] if isinstance(r.get("fixture_id"), str)},
                registered_baseline=registered_baseline), "rows": rows,
            "quality_score": {"status": "experimental_definition_only", "production_score": None, "top_eligible": False},
            "production_promotion": False, "paid_api_calls": 0}


def experimental_score(*, probability, historical_brier, independent_fixtures,
                       completeness, agreement, stability, evidence_before, forecast_at):
    """Unvalidated 0–100 research index; returns None when any component is absent.

    Features must be prepared from training data only, before this forecast.
    This function is deliberately disconnected from panel_links/v2_score/TOP.
    """
    if (any(not finite(x) or not 0 <= x <= 1 for x in
            (probability, historical_brier, completeness, agreement, stability))
        or type(independent_fixtures) is not int or independent_fixtures < 20
        or stamp(evidence_before) >= stamp(forecast_at)):
        return {"score": None, "status": "insufficient_or_leaking_evidence", "top_eligible": False}
    reliability = 1 - historical_brier
    support = min(1, independent_fixtures / 100)
    components = {"historical_reliability": reliability, "probability": probability,
                  "completeness": completeness, "agreement": agreement, "stability": stability}
    score = 100 * support * (.35*reliability + .15*probability + .20*completeness + .15*agreement + .15*stability)
    return {"score": round(score, 2), "components": components, "support_factor": support,
            "status": "experimental_unvalidated", "top_eligible": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("replay", "odds-dir", "priced-shadow", "holdout-start", "out"):
        p.add_argument("--"+k, required=True)
    a = p.parse_args()
    r = report(json.loads(Path(a.replay).read_text()), a.odds_dir,
               json.loads(Path(a.priced_shadow).read_text()), a.holdout_start)
    Path(a.out).write_text(json.dumps(r, ensure_ascii=False, allow_nan=False, indent=2)+"\n")
    print(json.dumps({"summary": r["summary"], "data_quality": {k: v for k, v in r["data_quality"].items() if k != "quarantine"}}, indent=2))


if __name__ == "__main__":
    main()
