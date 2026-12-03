"""Copy the exact, validated ABC and historical audit inputs for the two PDFs."""

from pathlib import Path
import tempfile
from zipfile import ZipFile

from github_models.panel_export import AUDIT_SOURCE, decode, odds_cycle, CYCLE_MEMBER
from tools.panel_auto_prepare import resolve_abc, member


def copy_inputs(odds, output, now):
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        day, run_id, audit = resolve_abc(odds, root, now)
        prefix = "reports/github_models/"
        audits = {f"filters/AUDIT_{day}.json", f"shadow/SHADOW_AUDIT_{day}.json"}
        paths = {name: root/"abc.zip" for name in (f"queues/{day}.json", f"filters/ABC_{day}.json", f"shadow/{day}.json")}
        paths.update({name: root/("abc_audit.zip" if audit is not None else "abc.zip") for name in audits})
        if audit is not None:
            queue = member(odds, "pitch_queue.json")
            source = odds_cycle(member(odds, CYCLE_MEMBER), queue)
            proof = decode(member(root/"abc_audit.zip", AUDIT_SOURCE))
            if (proof.get("forecast_day") != day or proof.get("frozen_at") != decode(queue)["generated_at_utc"]
                    or proof.get("source_attempt") != str(source["forecast_attempt"])):
                raise ValueError("split_audit_provenance_mismatch")
        for name, archive in paths.items():
            with ZipFile(archive) as z:
                if name.startswith("shadow/SHADOW_AUDIT_") and audit is None and prefix+name not in z.namelist():
                    continue  # The combined PDF composer historically allowed missing SHADOW audit.
                raw = z.read(prefix + name)
                if audit is not None and name in audits and decode(raw)["as_of_utc"] != proof["audit_at"]:
                    raise ValueError("split_audit_cutoff_mismatch")
                target = output / prefix / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(raw)
    return run_id
