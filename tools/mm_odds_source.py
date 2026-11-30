"""Verify the frozen source before a paid OddsPapi attempt."""

import argparse
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile

from github_models.panel_export import digest, inspect_zip
from tools.panel_prepare import MissingArtifact, fetch, run_and_artifacts, select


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
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--relative", type=Path, required=True)
    parser.add_argument("--attempt", type=int)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    proof = attest(args.archive, args.relative, args.attempt)
    with args.out.open("x", encoding="utf-8") as out:
        json.dump(proof, out)
        out.write("\n")


if __name__ == "__main__":
    main()
