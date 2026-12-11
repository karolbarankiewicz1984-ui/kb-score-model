"""Report presence of the verified MM-06 extension without logging private rows."""
import argparse
from pathlib import Path
from zipfile import ZipFile
from github_models.panel_export import decode, encode, digest
from tools.panel_publish import check


def inspect(path):
    check(path)
    with ZipFile(path) as z:
        audit = decode(z.read("AUDIT.json"))
    if "mm06" not in audit:
        return "base_only"
    d = audit["mm06"]
    if not isinstance(d, dict) or d.get("schema") != "multimodel-quality-delivery-v1":
        raise ValueError("invalid_mm06_delivery")
    v, report = d.get("verification"), d.get("report")
    if not isinstance(v, dict) or not isinstance(report, dict) or v.get("status") != "PASS":
        raise ValueError("mm06_not_verified")
    if v.get("report_sha256") != digest(encode(report)):
        raise ValueError("mm06_report_digest_mismatch")
    # This is delivery metadata, not a second full replay or authorization.
    return "verified_mm06"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle", type=Path)
    print(inspect(p.parse_args().bundle))


if __name__ == "__main__":
    main()
