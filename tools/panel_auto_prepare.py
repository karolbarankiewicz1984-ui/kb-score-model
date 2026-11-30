"""Select a same-day frozen bundle using ONLY existing successful Actions artifacts.

Run on a trusted operator machine/private CI. No provider requests, dispatch,
fallback to stale forecasts or publication. Publication remains a separate step.
"""
import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path
import shutil
import tempfile
from zipfile import ZipFile
from zoneinfo import ZoneInfo

from github_models.panel_export import AUDIT_SOURCE, CYCLE_MEMBER, build, decode, inspect_zip, odds_cycle, stamp
from tools.panel_prepare import REPO, ROLES, MissingArtifact, api, expected_run, fetch, verified_run
from tools.panel_publish import check, current_snapshot

WARSAW = ZoneInfo("Europe/Warsaw")
LIMIT = 10
WAITING = frozenset({"missing_successful_runs", "no_current_warsaw_day_odds", "waiting_for_split_audit", "audit_not_recent"})

def recent(role):
    workflow = ROLES[role][0].rsplit("/", 1)[1]
    data = api(f"/repos/{REPO}/actions/workflows/{workflow}/runs?branch=main&per_page={LIMIT}")
    runs = data["workflow_runs"]
    if len(runs) > LIMIT:
        raise ValueError("run_limit")
    successful = []
    for run in runs:
        if not expected_run(role, run):
            raise ValueError("invalid_run_metadata")
        if verified_run(role, run):
            successful.append(run)
            continue
        # A failed or queued rerun cannot hide the same run's immutable successful attempt.
        for number in range(run["run_attempt"] - 1, max(0, run["run_attempt"] - LIMIT), -1):
            older = api(f"/repos/{REPO}/actions/runs/{run['id']}/attempts/{number}")
            if not expected_run(role, older) or (older["id"], older["run_attempt"]) != (run["id"], number):
                raise ValueError("run_attempt_mismatch")
            if verified_run(role, older):
                successful.append(older)
                break
    return sorted(successful, key=lambda r: (stamp(r["created_at"]), r["id"]), reverse=True)

def member(path, name):
    with ZipFile(path) as z:
        inspect_zip(z)
        return z.read(name) if name in z.namelist() else None


def resolve_abc(odds_path, directory, now):
    """Resolve the exact forecast and, for split cycles, its successful audit attempt."""
    day = now.astimezone(WARSAW).date().isoformat()
    raw = member(odds_path, "pitch_queue.json")
    if raw is None:
        raise ValueError("missing_odds_queue")
    cutoff = stamp(decode(raw)["generated_at_utc"])
    if cutoff > now or cutoff.astimezone(WARSAW).date().isoformat() != day:
        raise ValueError("no_current_warsaw_day_odds")
    queue_name = f"reports/github_models/queues/{day}.json"
    forecast = directory / "abc.zip"
    provenance = member(odds_path, CYCLE_MEMBER)
    if provenance is not None:
        cycle = odds_cycle(provenance, raw)
        source = (cycle["forecast_run"], cycle["forecast_attempt"])
        split = cycle["layout"] == "split"
        fetch("forecast" if split else "abc", source[0], forecast, attempt=source[1])
        if member(forecast, queue_name) != raw:
            raise ValueError("no_exact_abc_queue_match")
        if not split:
            return day, source[0], None
        for audit in recent("abc_audit"):
            path = directory / "abc_audit.zip"
            try:
                fetch("abc_audit", audit["id"], path, attempt=audit["run_attempt"], source=source)
            except MissingArtifact:
                continue
            proof = member(path, AUDIT_SOURCE)
            if proof is None:
                raise ValueError("missing_split_audit_provenance")
            proof = decode(proof)
            if (proof.get("source_run"), proof.get("source_attempt")) != tuple(map(str, source)):
                raise ValueError("split_audit_provenance_mismatch")
            if not now - timedelta(hours=48) <= stamp(proof["audit_at"]) <= now:
                raise ValueError("audit_not_recent")
            return day, source[0], audit["id"]
        raise ValueError("waiting_for_split_audit")

    abc = recent("abc")
    if not abc:
        raise ValueError("missing_successful_runs")
    for run in abc:
        try:
            fetch("abc", run["id"], forecast, attempt=run.get("run_attempt"))
        except MissingArtifact:
            continue
        if member(forecast, queue_name) == raw:
            return day, run["id"], None
    raise ValueError("no_exact_abc_queue_match")


def prepare(out, now=None):
    now = now or datetime.now(timezone.utc)
    odds, audit = (recent(role) for role in ("odds", "audit"))
    if not odds or not audit:
        raise ValueError("missing_successful_runs")
    with tempfile.TemporaryDirectory() as d:
        directory = Path(d)
        paths = {role: directory / (role + ".zip") for role in ROLES}
        ids = {"odds": odds[0]["id"], "audit": audit[0]["id"]}
        fetch("odds", ids["odds"], paths["odds"], attempt=odds[0].get("run_attempt"))
        day, ids["abc"], abc_audit = resolve_abc(paths["odds"], directory, now)
        options = {}
        if abc_audit is not None:
            ids["abc_audit"] = abc_audit
            options["abc_audit_path"] = paths["abc_audit"]
        fetch("audit", ids["audit"], paths["audit"], attempt=audit[0].get("run_attempt"))
        candidate = directory / "candidate.zip"
        build(paths["abc"], paths["odds"], paths["audit"], day, ids, candidate, **options)
        manifest = check(candidate)
        current_snapshot(manifest, now)
        # Refuse to overwrite even a local output; publish only after validation.
        with candidate.open("rb") as src, Path(out).open("xb") as dst:
            shutil.copyfileobj(src, dst)
    return ids

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    ids = prepare(a.out)
    print("Validated current Warsaw-day snapshot; not published. Source run IDs:", ids)

if __name__ == "__main__":
    main()
