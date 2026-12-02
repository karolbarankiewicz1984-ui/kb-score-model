"""Exercise artifact joining, retry identity, and the paid boundary offline."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
import shutil
from subprocess import CalledProcessError, run
import tempfile
from threading import Lock
import unittest
from unittest.mock import Mock, patch
from zipfile import ZipFile

from github_models.panel_export import AUDIT_SOURCE, CYCLE_MEMBER, digest, encode, build
from tools import mm_paid_claim, mm_odds_source, mm_report_inputs, panel_auto_prepare as auto
from tools.panel_prepare import MissingArtifact, REPO, ROLES
from tests.test_mm_split_handoff import run_block


DAY = "2026-11-29"
FROZEN = DAY + "T16:17:00Z"
AUDIT_AT = DAY + "T16:27:09Z"
NOW = datetime(2026, 11, 29, 16, 33, tzinfo=timezone.utc)
PREFIX = "reports/github_models/"
QUEUE = PREFIX + f"queues/{DAY}.json"
RESULTS = "data/github_models/settlement_verified_results.json"
EVENTS = "data/github_models/settlement_verified_events.json"


def archive(path, entries):
    with ZipFile(path, "w") as bundle:
        for name, payload in entries.items():
            bundle.writestr(name, payload if isinstance(payload, bytes) else encode(payload))
    return path


def forecast_members():
    return {
        QUEUE: {"schema": "github-models-fixture-queue-v1", "generated_at_utc": FROZEN, "fixtures": []},
        PREFIX + f"filters/ABC_{DAY}.json": {"schema": "github-models-abc-v1", "input_cutoff_utc": FROZEN, "candidates": []},
        PREFIX + f"predictions/{DAY}.json": {"schema": "github-models-independent-predictions-v1", "generated_at_utc": FROZEN, "predictions": []},
        PREFIX + f"markets/{DAY}.json": {"schema": "github-models-event-markets-v1", "generated_at_utc": FROZEN, "markets": []},
        PREFIX + f"shadow/{DAY}.json": {"schema": "multimodel-v2-shadow-markets-v1", "generated_at_utc": FROZEN, "candidates": []},
        PREFIX + f"coverage/CYCLE_SOURCE_HEALTH_{DAY}.json": {},
    }


def audit_members():
    return {
        PREFIX + f"filters/AUDIT_{DAY}.json": {"schema": "abc-audit-v2", "as_of_utc": AUDIT_AT},
        PREFIX + f"shadow/SHADOW_AUDIT_{DAY}.json": {"schema": "multimodel-v2-shadow-audit-v1", "as_of_utc": AUDIT_AT},
        PREFIX + "api_final_manifest.json": {"schema": "v2-postmatch-public-verified-v1", "status": "ok"},
        RESULTS: [], EVENTS: [],
    }


def cycle(queue, **overrides):
    return {"schema": "multimodel-source-cycle-v1", "layout": "split", "forecast_run": 1, "forecast_attempt": 2,
            "queue_sha256": digest(queue), **overrides}


def metadata(role, run_id=1, run_attempt=2):
    return {"path": ROLES[role][0], "run_attempt": run_attempt, "id": run_id, "head_branch": "main",
            "status": "completed", "conclusion": "success", "repository": {"full_name": REPO}, "head_repository": {"full_name": REPO}}


class SplitIntegration(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.data = forecast_members()
        queue = encode(self.data[QUEUE])
        self.proof = {"schema": "multimodel-split-audit-source-v1", "source_run": "1", "source_attempt": "2",
                      "forecast_day": DAY, "frozen_at": FROZEN, "audit_at": AUDIT_AT,
                      "archive_commit": "a" * 40, "freeze_commit": "b" * 40, "engine_commit": "c" * 40,
                      "handoff_checksum_sha256": "a" * 64}
        self.odds = {
            "pitch_queue.json": queue, CYCLE_MEMBER: cycle(queue),
            "market_overlay.json": {"schema": "github-models-oddspapi-market-comparison-v1", "bookmakers": ["superbet.pl"], "research_only": True, "comparisons": []},
            "SHADOW_SUPERBET_OVERLAY.json": {"schema": "multimodel-v2-shadow-superbet-overlay-v1", "bookmaker": "superbet.pl", "forecast_cutoff_utc": FROZEN, "rows": []},
            "market_gaps.json": {}, "market_health.json": {},
        }
        resolved = audit_members()
        self.paths = {
            "abc": archive(self.root/"combined.zip", self.data | resolved),
            "forecast": archive(self.root/"forecast.zip", self.data),
            "abc_audit": archive(self.root/"split.zip", resolved | {AUDIT_SOURCE: self.proof}),
            "odds": archive(self.root/"odds.zip", self.odds),
            "audit": archive(self.root/"rolling.zip", {
                "REPLAY_AUDIT.json": {"schema": "github-models-oddspapi-frozen-audit-v1", "as_of_utc": AUDIT_AT},
                "PRICED_SHADOW_SETTLEMENT.json": {"schema": "multimodel-priced-shadow-outcomes-v1", "as_of_utc": AUDIT_AT, "entries": []},
                "MULTIMODEL_CALIBRATION_READINESS.json": {"schema": "multimodel-calibration-readiness-v1", "source_replay_as_of_utc": AUDIT_AT,
                    "source_shadow_as_of_utc": AUDIT_AT, "calibration_authorized": False},
                "DISCIPLINARY_SOURCE_COVERAGE.json": {}, "outcomes/source_manifest.json": {},
            }),
        }

    def fetch(self, role, run_id, path, *, attempt=None, source=None):
        if role == "abc_audit" and (run_id, attempt, source) != (4, 1, (1, 2)):
            raise MissingArtifact("missing_artifact:abc_audit")
        if role == "forecast":
            self.assertEqual((run_id, attempt), (1, 2))
        shutil.copyfile(self.paths[role], path)

    def run_sources(self, role):
        if role == "abc_audit":
            return [metadata(role, 5, 2), metadata(role, 4, 1)]
        return [metadata(role, {"abc": 1, "odds": 2, "audit": 3}[role])]

    def test_split_wait_then_original_attempt_joins_for_panel_and_pdfs(self):
        candidate = self.root/"panel.zip"
        with patch.object(auto, "fetch", side_effect=self.fetch), patch.object(auto, "recent", side_effect=self.run_sources) as recent:
            recent.side_effect = lambda role: [] if role == "abc_audit" else self.run_sources(role)
            with self.assertRaisesRegex(ValueError, "waiting_for_split_audit"):
                auto.prepare(candidate, NOW)
            self.assertFalse(candidate.exists())
            recent.side_effect = self.run_sources
            self.assertEqual(auto.prepare(candidate, NOW), {"abc": 1, "odds": 2, "audit": 3, "abc_audit": 4})
            self.assertEqual(mm_report_inputs.copy_inputs(self.paths["odds"], self.root/"pdf", NOW), 1)
        self.assertEqual((self.root/"pdf"/QUEUE).read_bytes(), self.odds["pitch_queue.json"])
        historical = archive(self.root/"old-odds.zip", {k:v for k,v in self.odds.items() if k != CYCLE_MEMBER})
        old = self.root/"historical.zip"
        build(self.paths["abc"], historical, self.paths["audit"], DAY, {"abc":1, "odds":2, "audit":3}, old)
        with ZipFile(old) as legacy, ZipFile(candidate) as split:
            for name in set(legacy.namelist()) - {"MANIFEST.json"}:
                self.assertEqual(legacy.read(name), split.read(name), name)

    def test_tampered_audit_and_bare_forecast_are_rejected(self):
        pack = self.root/"unsafe.zip"
        archive(self.paths["abc_audit"], audit_members() | {AUDIT_SOURCE: self.proof | {"source_attempt": "1"}})
        with patch.object(auto, "fetch", side_effect=self.fetch), patch.object(auto, "recent", side_effect=self.run_sources):
            with self.assertRaisesRegex(ValueError, "split_audit_provenance_mismatch"):
                auto.prepare(pack, NOW)
        self.assertFalse(pack.exists())
        with self.assertRaisesRegex(ValueError, "forecast_cycle_mismatch"):
            build(self.paths["forecast"], self.paths["odds"], self.paths["audit"], DAY, {"abc":1, "odds":2, "audit":3}, pack)

    def test_paid_odds_attestation_checks_all_archived_bytes(self):
        relative = Path(DAY)/"1.json"
        for folder, section in (("queues", "queues"), ("frozen", "predictions"), ("markets", "markets"), ("shadow", "shadow")):
            path = self.root/folder/relative
            path.parent.mkdir(parents=True)
            path.write_bytes(encode(self.data[PREFIX+f"{section}/{DAY}.json"]))
        fake = {"name": "split-audit-inputs-1-2", "expired": False}
        with patch.object(mm_odds_source, "run_and_artifacts", return_value=(metadata("forecast"), [fake])), patch.object(mm_odds_source, "fetch", side_effect=self.fetch):
            self.assertEqual(mm_odds_source.attest(self.root, relative, 2), self.odds[CYCLE_MEMBER])
            (self.root/"markets"/relative).write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "forecast_archive_mismatch:markets"):
                mm_odds_source.attest(self.root, relative, 2)


class OddsQueueWindowTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.archive = Path(directory.name)
        self.relative = Path("2026-11-30/46503352673.json")
        self.queue = self.archive / "queues" / self.relative
        for section in ("queues", "frozen", "markets"):
            path = self.archive / section / self.relative
            path.parent.mkdir(parents=True)
            path.write_bytes(b"{}")
        self.payload = {
            "schema": "github-models-fixture-queue-v1",
            "generated_at_utc": "2026-11-30T20:15:39.674184+00:00",
            "fixtures": [{"kickoff_utc": "2026-11-30T20:30:00Z"}, {"kickoff_utc": "2026-12-01T13:00:00Z"}],
        }
        self.queue.write_bytes(encode(self.payload))
        self.last_eligible = datetime(2026, 11, 30, 20, 24, 59, tzinfo=timezone.utc)

    def test_schedule_delay_consumes_the_kickoff_window(self):
        self.assertEqual(mm_odds_source.select_queue(self.archive, 46503352673, self.last_eligible), self.relative)
        for delay in (1, 195):
            now = self.last_eligible + timedelta(seconds=delay)
            with self.subTest(now=now), self.assertRaisesRegex(ValueError, "no_upcoming_fixtures_today"):
                mm_odds_source.queue_window(self.queue, now)

    def test_warsaw_midnight_invalidates_the_queue_before_utc_midnight(self):
        now = datetime(2026, 11, 30, 23, 0, tzinfo=timezone.utc)
        with self.assertRaisesRegex(ValueError, "queue_not_fresh_warsaw_day"):
            mm_odds_source.queue_window(self.queue, now)

    def test_same_day_queue_older_than_six_hours_is_rejected(self):
        self.payload["generated_at_utc"] = "2026-11-30T10:00:00Z"
        self.queue.write_bytes(encode(self.payload))
        with self.assertRaisesRegex(ValueError, "queue_not_fresh_warsaw_day"):
            mm_odds_source.queue_window(self.queue, self.last_eligible)

    def test_triggered_run_cannot_fall_back_to_another_complete_archive(self):
        self.assertEqual(mm_odds_source.select_queue(self.archive, None, self.last_eligible), self.relative)
        with self.assertRaisesRegex(ValueError, "incomplete_forecast_archive"):
            mm_odds_source.select_queue(self.archive, 46503352672, self.last_eligible)
        (self.archive / "markets" / self.relative).unlink()
        with self.assertRaisesRegex(ValueError, "incomplete_forecast_archive"):
            mm_odds_source.select_queue(self.archive, 46503352673, self.last_eligible)


class PaidClaimTests(unittest.TestCase):
    def test_two_concurrent_attempts_only_grant_one_paid_boundary(self):
        created = {}
        lock = Lock()
        commit = "a" * 40
        def api(path, *arguments):
            with lock:
                if arguments:
                    ref = arguments[3].removeprefix("ref=")
                    if ref in created:
                        raise CalledProcessError(1, "gh")
                    created[ref] = {"ref": ref, "object": {"sha": commit}}
                    return created[ref]
                return created["refs/" + path.split("/git/ref/")[1]]
        with patch.object(mm_paid_claim, "api", side_effect=api), ThreadPoolExecutor(2) as threads:
            results = [threads.submit(mm_paid_claim.claim, REPO, "forecast", DAY, commit, now=NOW) for _ in range(2)]
            self.assertCountEqual([x.result() for x in results], [False, True])
            with self.assertRaisesRegex(ValueError, "claim_not_current_warsaw_day"):
                mm_paid_claim.claim(REPO, "odds", "2026-11-28", commit, now=NOW)
        self.assertEqual(len(created), 1)

    def test_retry_stops_before_api(self):
        with patch.dict(os.environ, {"GITHUB_RUN_ATTEMPT": "2"}), patch("sys.argv", ["mm_paid_claim", "odds", DAY]), patch.object(mm_paid_claim, "claim") as claim:
            with self.assertRaisesRegex(SystemExit, "paid_workflow_retry_blocked"):
                mm_paid_claim.main()
            claim.assert_not_called()


class ReadinessEventTest(unittest.TestCase):
    def test_dispatch_verification_requests_only_a_private_dry_run(self):
        script = run_block("- name: Verify the dispatch credential with a private dry run", "mm-publication-ready.yml")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            arguments = root / "arguments.txt"
            client = root / "gh"
            client.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > "$ARGUMENTS"\n')
            client.chmod(0o700)
            env = {"PATH": f"{root}:{os.defpath}", "ARGUMENTS": str(arguments), "GH_TOKEN": ""}
            missing = run(["bash", "-c", script], env=env, capture_output=True, text=True)
            self.assertNotEqual(missing.returncode, 0)
            self.assertFalse(arguments.exists())
            verified = run(["bash", "-c", script], env=env | {"GH_TOKEN": "test-secret"}, capture_output=True, text=True, check=True)
            self.assertEqual(arguments.read_text().splitlines(), [
                "api", "--method", "POST",
                "repos/karolbarankiewicz1984-ui/multimodel-private-sync/actions/workflows/publish-panel.yml/dispatches",
                "-f", "ref=main", "-F", "inputs[publish]=false",
            ])
            self.assertEqual(verified.stdout.strip(), "DISPATCH_VERIFICATION_ACCEPTED")

    def test_missing_audit_and_duplicate_event_do_not_dispatch(self):
        block = run_block("- name: Join and validate existing sources", "mm-publication-ready.yml")
        script = block.split("python - <<'PY'\n", 1)[1].rsplit("\nPY", 1)[0]
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)/"output"
            today = datetime.now(auto.WARSAW).date().isoformat()
            env = {"GITHUB_OUTPUT": str(out), "GITHUB_REPOSITORY": REPO, "GITHUB_SHA": "a"*40}
            for prepare, reserve, sends in (
                (Mock(side_effect=ValueError("waiting_for_split_audit")), Mock(), False),
                (Mock(return_value={"abc": 1}), Mock(return_value=False), False),
                (Mock(return_value={"abc": 1}), Mock(return_value=True), True),
            ):
                with self.subTest(sends=sends, reserve=reserve), patch.dict(os.environ, env), patch.object(auto, "prepare", prepare), patch.object(mm_paid_claim, "claim", reserve), patch("tools.panel_publish.check", return_value={"day": today}), patch("tools.panel_publish.current_snapshot"):
                    exec(compile(script, "publication-readiness", "exec"), {})
                self.assertEqual(out.exists(), sends)
            self.assertEqual(out.read_text(), f"day={today}\n")

    def test_failed_rerun_does_not_replace_original_success(self):
        original = metadata("abc_audit", 4, 1) | {"created_at": FROZEN}
        failed = original | {"run_attempt": 2, "conclusion": "failure"}
        with patch.object(auto, "api", side_effect=({"workflow_runs": [failed]}, original)) as api:
            self.assertEqual(auto.recent("abc_audit"), [original])
            self.assertTrue(api.call_args.args[0].endswith("/runs/4/attempts/1"))
