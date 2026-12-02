"""Stage-one guard regression: all GitHub API calls are mocked."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from subprocess import CalledProcessError
from threading import Lock
from unittest import TestCase
from unittest.mock import patch
from tools import mm_paid_claim

ROOT = Path(__file__).resolve().parents[1]
DAY = "2026-12-02"
NOW = datetime(2026, 12, 2, 8, tzinfo=timezone.utc)
REPO = "example/test"
SHA = "a" * 40


class StageOneGuardTests(TestCase):
    def test_shared_daily_reservation_blocks_concurrent_attempts(self):
        refs = {}
        lock = Lock()
        def fake_api(path, *args):
            with lock:
                if args:
                    ref = args[3].removeprefix("ref=")
                    if ref in refs:
                        raise CalledProcessError(1, "gh")
                    refs[ref] = {"ref": ref, "object": {"sha": SHA}}
                    return refs[ref]
                return refs["refs/" + path.split("/git/ref/")[1]]
        with patch.object(mm_paid_claim, "api", side_effect=fake_api):
            for scope in ("forecast", "odds"):
                with ThreadPoolExecutor(4) as pool:
                    results = list(pool.map(lambda _: mm_paid_claim.claim(REPO, scope, DAY, SHA, now=NOW), range(4)))
                self.assertEqual(results.count(True), 1)
        self.assertEqual(len(refs), 2)

    def test_old_day_and_retry_never_create_ref(self):
        with patch.object(mm_paid_claim, "api") as api:
            with self.assertRaisesRegex(ValueError, "claim_not_current_warsaw_day"):
                mm_paid_claim.claim(REPO, "forecast", "2026-12-01", SHA, now=NOW)
            with patch.dict("os.environ", {"GITHUB_RUN_ATTEMPT": "2"}), patch("sys.argv", ["mm_paid_claim", "forecast", DAY]):
                with self.assertRaisesRegex(SystemExit, "paid_workflow_retry_blocked"):
                    mm_paid_claim.main()
            api.assert_not_called()

    def test_uncertain_reservation_fails_closed(self):
        with patch.object(mm_paid_claim, "api", side_effect=CalledProcessError(1, "gh")):
            with self.assertRaises(CalledProcessError):
                mm_paid_claim.claim(REPO, "forecast", DAY, SHA, now=NOW)
        with patch.object(mm_paid_claim, "api", return_value={"ref": "wrong"}):
            with self.assertRaisesRegex(ValueError, "claim_unconfirmed"):
                mm_paid_claim.claim(REPO, "odds", DAY, SHA, now=NOW)

    def test_guards_precede_provider_and_merge_cannot_trigger_abc(self):
        abc = (ROOT / ".github/workflows/github-models-v2-daily-audit.yml").read_text()
        odds = (ROOT / ".github/workflows/oddspapi-daily.yml").read_text()
        self.assertNotIn("\n  push:", abc)
        self.assertIn("cron: '17 7 * * *'", abc)
        for text, scope, key, provider in ((abc, "forecast", "CLAIM_DAY", "python -B -m github_models.pitchapi_fixtures"), (odds, "odds", "ODDS_CLAIM_DAY", "python -B -m github_models.oddspapi_collect")):
            self.assertIn("vars.MM_COLLECTION_ENABLED == 'true'", text)
            self.assertLess(text.index("tools.mm_paid_claim " + scope), text.index(provider))
            self.assertIn(key, text)
        self.assertLess(abc.index("external_dispatch_wrong_warsaw_day"), abc.index("tools.mm_paid_claim forecast"))
        collection = odds.split('- name: Collect only Superbet.pl', 1)[1]
        collector = collection.index('python -B -m github_models.oddspapi_collect')
        self.assertLess(collection.index('test "$ODDS_CLAIM_DAY" = "$(TZ=Europe/Warsaw date +%F)"'), collector)
        self.assertLess(collection.index('tools.mm_odds_source --check-queue'), collector)
