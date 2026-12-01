"""Reserve a Warsaw-day operation with a single atomic Git ref creation."""

import argparse
from datetime import datetime, timezone
import os
import subprocess
from zoneinfo import ZoneInfo

from tools.panel_prepare import api


REF_PREFIX = {"forecast": "mm-paid-forecast", "odds": "mm-paid-odds", "publish": "mm-publish-dispatch"}
WARSAW = ZoneInfo("Europe/Warsaw")


def claim(repository, scope, day, commit, *, now=None):
    current = (now or datetime.now(timezone.utc)).astimezone(WARSAW).date().isoformat()
    if scope not in REF_PREFIX or day != current:
        raise ValueError("claim_not_current_warsaw_day")
    name = f"tags/{REF_PREFIX[scope]}-{day}"
    ref = f"refs/{name}"
    try:
        result = api(f"/repos/{repository}/git/refs", "--method", "POST", "-f", f"ref={ref}", "-f", f"sha={commit}")
    except subprocess.CalledProcessError:
        existing = api(f"/repos/{repository}/git/ref/{name}")
        if existing.get("ref") != ref:
            raise ValueError("claim_unconfirmed")
        return False
    if result.get("ref") != ref or result.get("object", {}).get("sha") != commit:
        raise ValueError("claim_unconfirmed")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scope", choices=tuple(REF_PREFIX))
    parser.add_argument("day")
    args = parser.parse_args()
    if args.scope in {"forecast", "odds"} and os.environ["GITHUB_RUN_ATTEMPT"] != "1":
        raise SystemExit("paid_workflow_retry_blocked")
    if not claim(os.environ["GITHUB_REPOSITORY"], args.scope, args.day, os.environ["GITHUB_SHA"]):
        raise SystemExit(f"claim_already_exists:{args.scope}:{args.day}")
    print(f"Reserved {args.scope} on {args.day} (Europe/Warsaw)")


if __name__ == "__main__":
    main()
