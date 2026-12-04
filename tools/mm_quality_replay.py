"""Offline research adapter for the existing immutable ABC/SHADOW resolvers.

Run with the reviewed engine checkout on PYTHONPATH. This does not train models,
fetch results, alter archives or publish anything. Output is private research data.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import socket
import subprocess


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def replay(root, history_path, events_path, at):
    from github_models.abc_settlement import audit
    from github_models.shadow_audit import settle_one
    from github_models.settlement import CachedHistoricalPool, fixture_index, matching_outcomes

    root = Path(root)
    history = CachedHistoricalPool(load(history_path))
    events = CachedHistoricalPool(load(events_path))
    rows, sources, issues = [], [], Counter()
    for path in sorted((root / "frozen").glob("*/*.json")):
        rel = path.relative_to(root / "frozen")
        qp, mp, sp = (root / part / rel for part in ("queues", "markets", "shadow"))
        if not qp.is_file() or not mp.is_file():
            issues["incomplete_archive"] += 1
            continue
        predictions, markets, queue = load(path), load(mp), load(qp)
        fixtures = fixture_index(queue)
        pred, market = {}, {}
        for p in predictions["predictions"]:
            key = (str(p["fixture_id"]), p["model_id"])
            if key in pred:
                raise ValueError("duplicate_frozen_prediction")
            pred[key] = p
        for p in markets["markets"]:
            key = (str(p["fixture_id"]), p["market"], p["selection"], p["line"])
            if key in market:
                raise ValueError("ambiguous_frozen_market")
            market[key] = p
        # Reuse the production resolver and filter, with only archived evidence.
        chunk = audit(predictions, markets, queue, history, events, at)
        for row in chunk:
            fid = str(row["fixture_id"])
            if row["market"] in ("1X2", "double_chance"):
                a, b = (pred[(fid, m)] for m in ("github-elo", "callumfm-dixon-coles"))
                if a["frozen_at_utc"] != b["frozen_at_utc"]:
                    raise ValueError("cross_model_freeze_mismatch")
                p = a
                fields = {"1": ("p_home",), "X": ("p_draw",), "2": ("p_away",),
                          "1X": ("p_home", "p_draw"), "X2": ("p_draw", "p_away"),
                          "12": ("p_home", "p_away")}[row["selection"]]
                row["model_probabilities"] = {m: sum(r[k] for k in fields)
                                               for m, r in (("elo", a), ("dixon_coles", b))}
            else:
                p = market[(fid, row["market"], row["selection"], row["line"])]
                row["model_probabilities"] = {p["model_id"]: p["probability"]}
            row.update(frozen_at_utc=p["frozen_at_utc"], resolved_identity=p.get("resolved_identity"))
        if sp.is_file():
            shadow = load(sp)
            if shadow.get("schema") == "multimodel-v2-shadow-markets-v1":
                original = {(str(p["fixture_id"]), p["market"], p["selection"], p["line"]): p
                            for p in shadow["candidates"]}
                if len(original) != len(shadow["candidates"]):
                    raise ValueError("duplicate_shadow_forecast")
                for row in settle_one(shadow, queue, history, at):
                    p = original[(str(row["fixture_id"]), row["market"], row["selection"], row["line"])]
                    row.update(variant="SHADOW", resolved_identity=p.get("resolved_identity"),
                               model_probabilities={"shadow_poisson": p["probability"]})
                    chunk.append(row)
        for row in chunk:
            f = fixtures[str(row["fixture_id"])]
            row.update(kickoff_utc=f["kickoff_utc"], league=f["league"],
                       fixture_identity={k: f.get(k) for k in
                           ("home", "away", "league", "country_code", "league_id", "home_team_id", "away_team_id")},
                       archive=str(rel), as_of_utc=at)
            if row["status"] == "settled":
                pool = events if row["market"] in ("corners", "cards", "fouls") else history
                outcomes = matching_outcomes(f, pool, as_of_utc=at, resolved_identity=row["resolved_identity"])
                if len(outcomes) != 1 or not outcomes[0].get("fixture_id"):
                    raise ValueError("missing_exact_outcome_provenance")
                result = outcomes[0]
                row.update(source_fixture_id=result["fixture_id"],
                           result_published_at_utc=result["published_at_utc"],
                           result_completed_at_utc=result["completed_at_utc"],
                           actual_goals=[result.get("home_goals"), result.get("away_goals")],
                           actual_events=result.get("events"),
                           source_result_sha256=hashlib.sha256(json.dumps(result, sort_keys=True).encode()).hexdigest())
            rows.append(row)
        sources.append({"archive": str(rel), "sha256": {p.parent.parent.name: sha(p)
                        for p in (path, qp, mp, sp) if p.is_file()}})
        print("REPLAY_ARCHIVE=" + str(rel), flush=True)
    return {"schema": "multimodel-quality-replay-v1", "as_of_utc": at, "rows": rows,
            "sources": sources, "issues": dict(issues), "history_sha256": sha(history_path),
            "events_sha256": sha(events_path), "paid_api_calls": 0}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("archive-dir", "history", "events", "as-of", "out", "engine-sha", "archive-sha"):
        p.add_argument("--" + name, required=True)
    a = p.parse_args()
    import github_models.abc_settlement as engine
    engine_root = Path(engine.__file__).resolve().parents[1]
    for root, expected in ((engine_root, a.engine_sha), (Path(a.archive_dir), a.archive_sha)):
        actual = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
        if actual != expected or subprocess.check_output(
                ["git", "-C", str(root), "status", "--porcelain", "--untracked-files=no"], text=True).strip():
            raise ValueError("unreviewed_or_dirty_source_checkout")
    def blocked(*args, **kwargs):
        raise RuntimeError("network_forbidden_in_quality_replay")
    socket.socket = blocked
    socket.create_connection = blocked
    result = replay(a.archive_dir, a.history, a.events, a.as_of)
    result.update(engine_sha=a.engine_sha, archive_sha=a.archive_sha)
    Path(a.out).write_text(json.dumps(result, ensure_ascii=False, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
