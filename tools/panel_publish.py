"""MM-05 operator-side conditional private publication. No provider API calls.

Only run on a trusted machine or private CI, never upload the bundle as a
public GitHub artifact. No credentials in command arguments or output.
"""
import argparse
import json
from datetime import datetime, timedelta, timezone
import os
import re
import tempfile
from pathlib import Path
from zoneinfo import ZoneInfo
from zipfile import ZipFile
from github_models.panel_export import verify, MAX_BYTES, stamp, decode, encode, digest

KEY = "multimodel/latest.zip"

def manifest_core(m):
    return {k:v for k,v in m.items() if k not in ("files", "generated_at_utc")}


def compare(current, previous):
    for field in ("forecast_cutoff_utc", "audit_as_of_utc"):
        if stamp(current[field]) < stamp(previous[field]):
            raise ValueError("older_snapshot:" + field)
    if all(stamp(current[f]) == stamp(previous[f]) for f in ("forecast_cutoff_utc", "audit_as_of_utc")):
        if (encode(manifest_core(current)) != encode(manifest_core(previous)) or
                encode(current["files"]) != encode(previous["files"])):
            raise ValueError("same_cutoff_conflicting_payload")
        return False
    return True

def same_observation_only(current_path, previous_path, current, previous, *, now):
    """Recognize only a regenerated observation timestamp; NEVER authorize a write.

    Both manifests must already have passed check(). Every source and every
    non-AUDIT payload must be identical. A changed receipt, result, report,
    provenance, or even a different cutoff is still a conflict.
    """
    fields = ("forecast_cutoff_utc", "audit_as_of_utc")
    if any(stamp(current[f]) != stamp(previous[f]) for f in fields):
        return False
    if encode(manifest_core(current)) != encode(manifest_core(previous)):
        return False
    if set(current["files"]) != set(previous["files"]):
        return False
    if any(encode(current["files"][k]) != encode(previous["files"][k])
           for k in current["files"] if k != "AUDIT.json"):
        return False

    if any(set(m["files"]["AUDIT.json"]) != {"sha256", "bytes"} for m in (current, previous)):
        return False

    def audit_core(path):
        with ZipFile(path) as z:
            raw=z.read("AUDIT.json")
        audit = decode(raw)
        if raw != encode(audit):
            return None
        d = audit.get("mm06")
        if not isinstance(d, dict) or d.get("schema") != "multimodel-quality-delivery-v1":
            return None
        report, v, progress = d.get("report"), d.get("verification"), d.get("holdout_progress")
        if not all(isinstance(x, dict) for x in (report, v, progress)):
            return None
        if v.get("status") != "PASS" or v.get("report_sha256") != digest(encode(report)):
            return None
        if progress.get("schema") != "multimodel-holdout-progress-v1":
            return None
        if any(progress.get(k) is not False for k in
               ("independent_validation_ready", "calibration_authorized", "top_eligible")):
            return None
        if type(progress.get("independent_settled_fixtures")) is not int or progress["independent_settled_fixtures"] != 0:
            return None
        try:
            as_of = stamp(progress["as_of_utc"])
            if not stamp(progress["registered_start_utc"]) <= as_of <= now:
                return None
            if any(stamp(a["artifact_created_at"]) > as_of for a in progress["artifacts"]):
                return None
        except (KeyError, TypeError, ValueError, AttributeError):
            return None
        del progress["as_of_utc"]
        return as_of, encode(audit)

    a, b = audit_core(current_path), audit_core(previous_path)
    if a is None or b is None or a[0] <= b[0] or a[1] != b[1]:
        return False
    print("MM06_NORMALIZED_AUDIT_SHA256="+digest(a[1]))
    return True


def comparison_evidence(current_path, previous_path, current, previous):
    """Private CI logs: integrity hashes and difference categories only, no rows."""
    def evidence(path,m):
        return dict(zip_sha256=digest(Path(path).read_bytes()),
                    manifest_core_sha256=digest(encode(manifest_core(m))),
                    files={k:v["sha256"] for k,v in sorted(m["files"].items())})
    print("MM_SNAPSHOT_COMPARE="+json.dumps(dict(
        current=evidence(current_path,current),previous=evidence(previous_path,previous),
        changed_files=[k for k in sorted(current["files"]) if
                       encode(current["files"][k])!=encode(previous["files"][k])],
        manifest_core_changed=encode(manifest_core(current))!=encode(manifest_core(previous)),
        generation_changed=current.get("generated_at_utc")!=previous.get("generated_at_utc")),sort_keys=True))



def check(path):
    if Path(path).stat().st_size > MAX_BYTES:
        raise ValueError("compressed_bundle_too_large")
    manifest = verify(path)
    if manifest.get("publication") != "local_only" or manifest.get("historical_snapshot") is not True:
        raise ValueError("unsupported_manifest")
    sources = manifest["sources"]
    expected = {"abc", "odds", "audit"}
    if set(sources) not in (expected, expected | {"abc_audit"}):
        raise ValueError("invalid_manifest_sources")
    for role in sources:
        if type(manifest["sources"][role]["run_id"]) is not int or manifest["sources"][role]["run_id"] <= 0:
            raise ValueError("invalid_source_run_id")
    return manifest

def validate_observation_clock(path, now):
    with ZipFile(path) as z:
        audit=decode(z.read("AUDIT.json"))
    if "mm06" not in audit:
        return
    try:
        progress=audit["mm06"]["holdout_progress"]
        as_of=stamp(progress["as_of_utc"])
        if not stamp(progress["registered_start_utc"]) <= as_of <= now:
            raise ValueError("invalid_observation_chronology")
        if any(stamp(a["artifact_created_at"]) > as_of for a in progress["artifacts"]):
            raise ValueError("invalid_observation_chronology")
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise ValueError("invalid_observation_chronology") from exc


def current_snapshot(manifest, now):
    forecast = stamp(manifest["forecast_cutoff_utc"])
    audit = stamp(manifest["audit_as_of_utc"])
    oldest = stamp(manifest.get("oldest_audit_as_of_utc", manifest["audit_as_of_utc"]))
    warsaw = ZoneInfo("Europe/Warsaw")
    if forecast > now or forecast.astimezone(warsaw).date() != now.astimezone(warsaw).date():
        raise ValueError("no_current_warsaw_day_odds")
    if not now - timedelta(hours=48) <= oldest <= audit <= now:
        raise ValueError("audit_not_recent")


def publish(client, bucket, path, *, clock=lambda: datetime.now(timezone.utc)):
    manifest = check(path)
    now=clock()
    current_snapshot(manifest, now)
    validate_observation_clock(path, now)
    condition = {"IfNoneMatch": "*"}
    try:
        old = client.get_object(Bucket=bucket, Key=KEY)
    except Exception as e:
        code = getattr(e, "response", {}).get("Error", {}).get("Code")
        if code not in ("NoSuchKey", "404", "NotFound"):
            raise
    else:
        stream = old["Body"]
        try:
            if not 0 < old["ContentLength"] <= MAX_BYTES:
                raise ValueError("invalid_previous_bundle_size")
            with tempfile.TemporaryDirectory() as d:
                previous_path = Path(d) / "previous.zip"
                with previous_path.open("wb") as f:
                    total = 0
                    for chunk in iter(lambda: stream.read(1024*1024), b""):
                        total += len(chunk)
                        if total > old["ContentLength"] or total > MAX_BYTES:
                            raise ValueError("oversize_previous_bundle")
                        f.write(chunk)
                    if total != old["ContentLength"]:
                        raise ValueError("truncated_previous_bundle")
                previous = check(previous_path)
                validate_observation_clock(previous_path, now)
                comparison_evidence(path, previous_path, manifest, previous)
                try:
                    newer = compare(manifest, previous)
                except ValueError as exc:
                    if (str(exc) != "same_cutoff_conflicting_payload" or
                            not same_observation_only(path, previous_path, manifest, previous, now=clock())):
                        raise
                    print("MM06_REPEAT_OBSERVATION_ONLY=unchanged")
                    return "unchanged"
                if not newer:
                    return "unchanged"
            condition = {"IfMatch": old["ETag"]}
        finally:
            stream.close()
    # A download/compare can straddle Warsaw midnight or the rolling audit limit.
    current_snapshot(manifest, clock())
    with Path(path).open("rb") as f:
        client.put_object(Bucket=bucket, Key=KEY, Body=f, ContentType="application/zip",
                          CacheControl="private, no-store, max-age=0", **condition)
    return "published"

def main():
    p=argparse.ArgumentParser()
    p.add_argument("bundle", type=Path)
    p.add_argument("--publish-private", action="store_true", help="Explicitly write to configured private R2 bucket")
    a=p.parse_args()
    manifest=check(a.bundle)
    print("Validated forecast cutoff:",manifest["forecast_cutoff_utc"],"audit:",manifest["audit_as_of_utc"])
    if not a.publish_private:
        print("Dry run; no network or upload.")
        return
    current_snapshot(manifest, datetime.now(timezone.utc))
    import boto3
    account=os.environ["MM_R2_ACCOUNT_ID"]
    bucket=os.environ["MM_R2_BUCKET"]
    if not re.fullmatch(r"[a-fA-F0-9]{32}",account) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,61}[a-z0-9]",bucket):
        raise ValueError("invalid_private_storage_config")
    s3=boto3.client("s3",endpoint_url=f"https://{account}.r2.cloudflarestorage.com",
                    region_name="auto",aws_access_key_id=os.environ["AWS_ACCESS_KEY_ID"],
                    aws_secret_access_key=os.environ["AWS_SECRET_ACCESS_KEY"])
    # Account operator must ensure bucket has no public URLs or bindings.
    print(publish(s3,bucket,a.bundle))

if __name__=="__main__":
    main()
