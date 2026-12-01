"""Verify the frozen source before a paid OddsPapi attempt."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile

from github_models.panel_export import decode, digest, inspect_zip
from github_models.report_freshness import MAX_AGE, MIN_LEAD, WARSAW, aware
from tools.panel_prepare import MissingArtifact, fetch, run_and_artifacts, select


def queue_window(path, now):
    """Return the Warsaw-day fixture count and cutoff for an eligible queue."""
    queue = decode(path.read_bytes())
    if (not isinstance(queue, dict) or queue.get("schema") != "github-models-fixture-queue-v1"
            or not isinstance(queue.get("fixtures"), list)):
        raise ValueError("invalid_fixture_queue")
    day = now.astimezone(WARSAW).date()
    cutoff = aware(queue.get("generated_at_utc"), "queue_generated_at_utc")
    if cutoff > now or now - cutoff > MAX_AGE or cutoff.astimezone(WARSAW).date() != day:
        raise ValueError("queue_not_fresh_warsaw_day")
    future = 0
    for row in queue["fixtures"]:
        if not isinstance(row, dict):
            raise ValueError("invalid_fixture_queue")
        kickoff = aware(row.get("kickoff_utc"), "fixture_kickoff_utc")
        if kickoff.astimezone(WARSAW).date() == day and kickoff > now + MIN_LEAD:
            future += 1
    if not future:
        raise ValueError("no_upcoming_fixtures_today")
    return future, cutoff


def select_queue(archive, trigger_run, now):
    day = now.astimezone(WARSAW).date().isoformat()
    root = archive / "queues"

    def rank(relative):
        if not all((archive / section / relative).is_file() for section in ("queues", "frozen", "markets")):
            raise ValueError("incomplete_forecast_archive")
        return queue_window(root / relative, now)

    if trigger_run is not None:
        relative = Path(day) / f"{trigger_run}.json"
        rank(relative)
        return relative

    candidates = []
    for path in sorted((root / day).glob("*.json")):
        relative = path.relative_to(root)
        try:
            candidates.append((rank(relative), relative))
        except (OSError, ValueError):
            continue
    if not candidates:
        raise ValueError("no_fresh_warsaw_day_queue_with_unstarted_fixtures")
    return max(candidates, key=lambda row: row[0])[1]


def attest(archive, relative, attempt):
    day, filename = relative.parts
    run_id = int(relative.stem)
    if str(run_id) + ".json" != filename:
        raise ValueError("invalid_forecast_run_path")
    run, artifacts = run_and_artifacts(run_id, attempt)
    attempt = run["run_attempt"]
    try:
        select("abc", run, artifacts)
    except MissingArtifact:
        handoff = f"split-audit-inputs-{run_id}-{attempt}"
        if not any(a.get("name") == handoff and a.get("expired") is False for a in artifacts):
            raise ValueError("missing_forecast_handoff")
        role, layout = "forecast", "split"
    else:
        role, layout = "abc", "combined"

    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "forecast.zip"
        fetch(role, run_id, path, attempt=attempt)
        with ZipFile(path) as source:
            inspect_zip(source)
            for local, remote in (("queues", "queues"), ("frozen", "predictions"), ("markets", "markets"), ("shadow", "shadow")):
                original = archive / local / relative
                name = f"reports/github_models/{remote}/{day}.json"
                if local == "shadow" and not original.exists() and name not in source.namelist():
                    continue
                if original.read_bytes() != source.read(name):
                    raise ValueError(f"forecast_archive_mismatch:{local}")
    return {"schema": "multimodel-source-cycle-v1", "forecast_run": run_id, "forecast_attempt": attempt,
            "layout": layout, "queue_sha256": digest((archive / "queues" / relative).read_bytes())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    operation = parser.add_mutually_exclusive_group(required=True)
    operation.add_argument("--archive", type=Path)
    operation.add_argument("--check-queue", type=Path)
    parser.add_argument("--trigger-run", type=int)
    parser.add_argument("--attempt", type=int)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    if args.archive is not None and args.out is None:
        parser.error("--archive requires --out")
    if args.trigger_run is not None or args.attempt is not None:
        if not (args.trigger_run and args.trigger_run > 0 and args.attempt and args.attempt > 0):
            parser.error("--trigger-run and --attempt require positive integers")

    now = datetime.now(timezone.utc)
    try:
        if args.check_queue is not None:
            queue_window(args.check_queue, now)
            return
        relative = select_queue(args.archive, args.trigger_run, now)
    except (OSError, ValueError) as exc:
        raise SystemExit(f"ODDSPAPI_SOURCE_BLOCKED: {exc}; no_paid_api_calls") from None

    proof = attest(args.archive, relative, args.attempt)
    with args.out.open("x", encoding="utf-8") as out:
        json.dump(proof, out)
        out.write("\n")
    print(relative.as_posix())


if __name__ == "__main__":
    main()
