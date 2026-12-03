"""Prepare a local bundle from explicitly selected successful GitHub runs.

Uses existing artifacts only, not dispatch or sports provider APIs. Requires
authenticated gh CLI. No upload. Run from repository root.
"""
import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path
from github_models.panel_export import build, MAX_BYTES
from tools.panel_publish import check

REPO="karolbarankiewicz1984-ui/kb-score-model"
ROLES={
    "abc":(".github/workflows/github-models-v2-daily-audit.yml", "github-models-v2-abc-complete-"),
    "odds":(".github/workflows/oddspapi-daily.yml","oddspapi-daily"),
    "audit":(".github/workflows/oddspapi-audit.yml","oddspapi-rolling-audit"),
    "forecast":(".github/workflows/github-models-v2-daily-audit.yml", "github-models-v2-abc-forecast-"),
    "abc_audit":(".github/workflows/mm-split-audit.yml", "split-audit-output-"),
}


class MissingArtifact(ValueError):
    """The named snapshot has yet to become available."""


def api(path, *args):
    return json.loads(subprocess.check_output(["gh", "api", path, *args]))


def expected_run(role, run):
    return (run.get("path") == ROLES[role][0] and run.get("head_branch") == "main"
            and (run.get("repository") or {}).get("full_name") == REPO
            and (run.get("head_repository") or {}).get("full_name") == REPO
            and all(type(run.get(field)) is int and run[field] > 0 for field in ("id", "run_attempt")))


def verified_run(role, run):
    return expected_run(role, run) and run.get("status") == "completed" and run.get("conclusion") == "success"


def select(role, run, artifacts, *, source=None):
    _, name = ROLES[role]
    if not verified_run(role, run):
        raise ValueError("unverified_source_run:"+role)
    expected = name
    if role in {"abc", "forecast", "abc_audit"}:
        if role == "abc_audit":
            if not source:
                raise ValueError("forecast_source_required")
            expected += f"{source[0]}-{source[1]}-"
        expected += f"{run['id']}-{run['run_attempt']}"
    matches=[a for a in artifacts if a.get("name")==expected and a.get("expired") is False and type(a.get("size_in_bytes")) is int and 0<a["size_in_bytes"]<=MAX_BYTES]
    if not matches:
        raise MissingArtifact("missing_artifact:" + role)
    if len(matches) != 1:
        raise ValueError("ambiguous_artifact:" + role)
    return matches[0]


def run_and_artifacts(run_id, attempt=None):
    base=f"/repos/{REPO}/actions"
    suffix = f"/attempts/{attempt}" if attempt is not None else ""
    run=api(f"{base}/runs/{run_id}{suffix}")
    if run.get("id") != run_id or (attempt is not None and run.get("run_attempt") != attempt):
        raise ValueError("run_attempt_mismatch")
    listing=api(f"{base}/runs/{run_id}/artifacts?per_page=100")
    if listing["total_count"]!=len(listing["artifacts"]): raise ValueError("artifact_list_incomplete")
    return run, listing["artifacts"]


def fetch(role, run_id, path, *, attempt=None, source=None):
    run, artifacts = run_and_artifacts(run_id, attempt)
    artifact = select(role, run, artifacts, source=source)
    try:
        with path.open("wb") as f:
            subprocess.run(["gh", "api", f"/repos/{REPO}/actions/artifacts/{artifact['id']}/zip"], stdout=f, check=True)
        if path.stat().st_size > MAX_BYTES:
            raise ValueError("download_too_large")
        if role in {"forecast", "abc_audit"} and not artifact.get("digest"):
            raise ValueError("missing_artifact_digest")
        if artifact.get("digest") and artifact["digest"] != "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest():
            raise ValueError("artifact_digest_mismatch")
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return artifact["id"]
def main():
    p=argparse.ArgumentParser();p.add_argument("--day",required=True)
    roles = ("abc", "odds", "audit")
    for role in roles:p.add_argument("--"+role+"-run",required=True,type=int)
    p.add_argument("--abc-attempt", type=int)
    p.add_argument("--abc-audit-run", type=int)
    p.add_argument("--abc-audit-attempt", type=int)
    p.add_argument("--out",required=True,type=Path);a=p.parse_args()
    runs={role:getattr(a,role+"_run") for role in roles}
    if min(runs.values())<=0:raise ValueError("invalid_run_id")
    if a.abc_audit_run is not None or a.abc_audit_attempt is not None:
        if not all(x is not None and x > 0 for x in (a.abc_attempt, a.abc_audit_run, a.abc_audit_attempt)):
            p.error("split input requires --abc-attempt, --abc-audit-run and --abc-audit-attempt")
        runs["abc_audit"] = a.abc_audit_run
    with tempfile.TemporaryDirectory() as d:
        paths={role:Path(d)/(role+".zip") for role in runs}
        print("abc artifact", fetch("forecast" if "abc_audit" in runs else "abc", runs["abc"], paths["abc"], attempt=a.abc_attempt))
        for role in ("odds", "audit"):
            print(role, "artifact", fetch(role, runs[role], paths[role]))
        if "abc_audit" in runs:
            print("abc_audit artifact", fetch("abc_audit", runs["abc_audit"], paths["abc_audit"],
                                               attempt=a.abc_audit_attempt, source=(runs["abc"], a.abc_attempt)))
        build(paths["abc"],paths["odds"],paths["audit"],a.day,runs,a.out,abc_audit_path=paths.get("abc_audit"))
        check(a.out)
    print("Local bundle ready; not published.")
if __name__=="__main__":main()
