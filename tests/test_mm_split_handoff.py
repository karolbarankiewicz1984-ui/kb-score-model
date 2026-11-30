"""Offline tests of the exact inert split-audit workflow scripts."""
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from zoneinfo import ZoneInfo

WORKFLOWS = Path(__file__).resolve().parents[1] / ".github/workflows"

def run_block(marker, workflow="mm-split-audit-candidate.yml"):
    lines = (WORKFLOWS / workflow).read_text(encoding="utf-8").splitlines()
    start = lines.index("      " + marker)
    pos = next(i for i in range(start + 1, len(lines)) if lines[i] == "        run: |")
    body = []
    for line in lines[pos + 1:]:
        if line and not line.startswith("          "):
            break
        body.append(line[10:] if line else "")
    if not body:
        raise AssertionError("missing workflow script")
    return "\n".join(body) + "\n"

class HandoffTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.handoff = self.root / "handoff"
        self.handoff.mkdir()
        self.files = {
            "archive_commit.txt": "a" * 40,
            "freeze_commit.txt": "b" * 40,
            "engine_commit.txt": "c" * 40,
            "frozen_at.txt": "2026-11-28T23:10:00+00:00",
            "audit_at.txt": "2026-11-29T00:00:00Z",
            "forecast_day.txt": "2026-11-29",
            "source_run.txt": "123",
            "source_attempt.txt": "2",
            "verified_results.json": "[]",
            "verified_events.json": "[]",
            "api_final_manifest.json": json.dumps({
                "schema": "v2-postmatch-public-verified-v1", "status": "ok",
                "api_football_used": False, "observed_at_utc": "2026-11-29T00:00:00.100000+00:00",
            }),
            "FROZEN_SHA256SUMS": "",
        }
        self.env = dict(os.environ, GITHUB_ENV=str(self.root / "env"), GITHUB_OUTPUT=str(self.root / "output"),
                        SOURCE_RUN="123", SOURCE_ATTEMPT="2", FORECAST_DAY="2026-11-29")
        self.write_files()

    def write_files(self):
        rows = []
        for name, value in self.files.items():
            path = self.handoff / name
            path.write_text(value + "\n", encoding="utf-8")
            rows.append(hashlib.sha256(path.read_bytes()).hexdigest() + "  " + name)
        (self.handoff / "SHA256SUMS").write_text("\n".join(rows) + "\n", encoding="utf-8")

    def pins(self):
        return subprocess.run(["bash", "-c", run_block("- id: pins")], cwd=self.root, env=self.env, capture_output=True, text=True, timeout=10)

    def rejected(self):
        result = self.pins()
        self.assertNotEqual(result.returncode, 0, result.stdout)

    def test_valid_handoff_crosses_warsaw_midnight(self):
        result = self.pins()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("FORECAST_DAY=2026-11-29\n", (self.root / "env").read_text())
        self.assertIn("AUDIT_AT=2026-11-29T00:00:00Z\n", (self.root / "env").read_text())
        self.assertIn("archive=" + "a" * 40, (self.root / "output").read_text())

    def test_changed_evidence(self):
        (self.handoff / "verified_events.json").write_text("[1]")
        self.rejected()

    def test_missing_evidence(self):
        (self.handoff / "verified_results.json").unlink()
        self.rejected()

    def test_extra_file(self):
        (self.handoff / "extra").write_text("unexpected")
        self.rejected()

    def test_duplicate_checksum(self):
        path = self.handoff / "SHA256SUMS"
        path.write_text(path.read_text() + path.read_text().splitlines()[0] + "\n")
        self.rejected()

    def test_wrong_local_day(self):
        self.files["forecast_day.txt"] = "2026-11-28"
        self.write_files()
        self.rejected()

    def test_audit_before_freeze(self):
        self.files["audit_at.txt"] = "2026-11-28T22:00:00Z"
        self.write_files()
        self.rejected()

    def test_missing_timezone(self):
        self.files["audit_at.txt"] = "2026-11-29T00:00:00"
        self.write_files()
        self.rejected()

    def test_invalid_engine_pin(self):
        self.files["engine_commit.txt"] = "main"
        self.write_files()
        self.rejected()

    def test_wrong_source_attempt(self):
        self.files["source_attempt.txt"] = "1"
        self.write_files()
        self.rejected()

    def test_observations_after_cutoff(self):
        self.files["api_final_manifest.json"] = self.files["api_final_manifest.json"].replace("00:00:00", "00:00:01")
        self.write_files()
        self.rejected()


class RunMetadataTest(unittest.TestCase):
    def test_requires_exact_successful_same_repository_attempt(self):
        repository = "owner/repository"
        metadata = {
            "id": 123, "run_attempt": 2, "status": "completed", "conclusion": "success",
            "repository": {"full_name": repository}, "head_repository": {"full_name": repository},
            "head_branch": "main", "path": ".github/workflows/mm-split-forecast-candidate.yml",
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            gh = root / "gh"
            gh.write_text('#!/bin/bash\n[[ "$*" == "api repos/owner/repository/actions/runs/123/attempts/2" ]] && cat metadata.json\n')
            gh.chmod(0o755)
            env = dict(os.environ, PATH=f"{root}{os.pathsep}{os.environ['PATH']}",
                       GITHUB_REPOSITORY=repository, SOURCE_RUN="123", SOURCE_ATTEMPT="2")
            marker = "- name: Verify successful source run and attempt"
            for patch in ({}, {"run_attempt": 1}, {"head_repository": {"full_name": "fork/repository"}},
                          {"head_branch": "feature"}, {"path": ".github/workflows/other.yml"},
                          {"conclusion": "cancelled"}, {"status": "in_progress"}):
                with self.subTest(patch=patch):
                    (root / "metadata.json").write_text(json.dumps(metadata | patch))
                    result = subprocess.run(["bash", "-c", run_block(marker)], cwd=root, env=env,
                                            capture_output=True, text=True, timeout=10)
                    self.assertEqual(result.returncode == 0, not patch, result.stderr)


class ArchiveTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "source"
        self.source.mkdir()
        self.archive = self.root / "engine" / "research_archive"
        self.handoff = self.root / "handoff"
        self.handoff.mkdir()
        self.env = dict(os.environ, GIT_AUTHOR_NAME="Archive Test", GIT_AUTHOR_EMAIL="test@example.invalid",
                        GIT_COMMITTER_NAME="Archive Test", GIT_COMMITTER_EMAIL="test@example.invalid",
                        SOURCE_RUN="123", FORECAST_DAY="2026-11-29")
        self.cutoff = "2026-11-28T23:10:00+00:00"
        self.git("init", "-q")
        (self.source / "README").write_text("existing archive\n")
        self.commit("archive before freeze")
        self.env["ARCHIVE_SHA"] = self.git("rev-parse", "HEAD")
        self.archive.parent.mkdir()
        self.git("clone", "-q", self.source.as_uri(), str(self.archive))
        (self.handoff / "frozen_at.txt").write_text(self.cutoff + "\n")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.source), *args], env=self.env, text=True).strip()

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-qm", message)

    def freeze(self, *kinds):
        digests = []
        for kind in kinds:
            path = self.source / kind / self.env["FORECAST_DAY"] / "123.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({"generated_at_utc": self.cutoff, "kind": kind}) + "\n")
            digests.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {kind}\n")
        (self.handoff / "FROZEN_SHA256SUMS").write_text("".join(digests))
        self.commit("freeze")
        self.env["FREEZE_SHA"] = self.git("rev-parse", "HEAD")

    def lineage(self):
        return subprocess.run(["bash", "-c", run_block("- name: Verify archive lineage and frozen entries")],
                              cwd=self.root, env=self.env, text=True, capture_output=True, timeout=10)

    def test_valid_archive_with_shadow(self):
        self.freeze("frozen", "queues", "markets", "shadow")
        result = self.lineage()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_valid_archive_without_optional_shadow(self):
        self.freeze("frozen", "queues", "markets")
        result = self.lineage()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_archive_parent_must_match(self):
        (self.source / "intervening").write_text("independent commit\n")
        self.commit("intervening commit")
        self.freeze("frozen", "queues", "markets")
        self.assertIn("only parent", self.lineage().stderr)

    def test_archive_rejects_unrelated_changes(self):
        (self.source / "README").write_text("changed history\n")
        self.freeze("frozen", "queues", "markets")
        self.assertIn("exclusively add", self.lineage().stderr)

    def test_archive_rejects_unexpected_bytes(self):
        self.freeze("frozen", "queues", "markets")
        path = self.handoff / "FROZEN_SHA256SUMS"
        rows = path.read_text().splitlines()
        rows[0] = "0" * 64 + "  frozen"
        path.write_text("\n".join(rows) + "\n")
        self.assertIn("does not match handoff: frozen", self.lineage().stderr)

    def test_archive_rejects_missing_kind(self):
        self.freeze("frozen", "queues")
        self.assertIn("missing frozen entry digest", self.lineage().stderr)

    def test_archive_rejects_other_cutoff(self):
        self.freeze("frozen", "queues", "markets")
        (self.handoff / "frozen_at.txt").write_text("2026-11-28T23:11:00+00:00\n")
        self.assertIn("does not match handoff: frozen", self.lineage().stderr)

    def test_producer_handoff_passes_consumer_and_archive_checks(self):
        frozen = datetime.now(timezone.utc) - timedelta(minutes=1)
        self.cutoff = frozen.isoformat()
        self.env["FORECAST_DAY"] = frozen.astimezone(ZoneInfo("Europe/Warsaw")).date().isoformat()
        self.freeze("frozen", "queues", "markets")
        producer = self.source
        (producer / "archive_write").symlink_to(self.source, target_is_directory=True)
        (producer / "audit_archive_commit.txt").write_text(self.env["ARCHIVE_SHA"] + "\n")
        evidence = producer / "data/github_models"
        evidence.mkdir(parents=True)
        for name in ("verified_results.json", "verified_events.json"):
            (evidence / name).write_text("[]\n")
        for folder, kind in (("predictions", "frozen"), ("queues", "queues"), ("markets", "markets")):
            day = self.env["FORECAST_DAY"]
            path = producer / "reports/github_models" / folder / f"{day}.json"
            path.parent.mkdir(parents=True)
            path.write_bytes((producer / kind / day / "123.json").read_bytes())

        self.env.update(GITHUB_RUN_ID="123", GITHUB_RUN_ATTEMPT="2", SOURCE_ATTEMPT="2", FROZEN_AT=self.cutoff,
                        GITHUB_ENV=str(self.root / "env"), GITHUB_OUTPUT=str(self.root / "output"))
        capture = run_block("- name: Capture immutable audit inputs", "mm-split-forecast-candidate.yml")
        result = subprocess.run(["bash", "-c", capture], cwd=producer, env=self.env,
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        for path in (producer / "split_inputs").iterdir():
            (self.handoff / path.name).write_bytes(path.read_bytes())
        result = subprocess.run(["bash", "-c", run_block("- id: pins")], cwd=self.root, env=self.env,
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.lineage()
        self.assertEqual(result.returncode, 0, result.stderr)

if __name__ == "__main__":
    unittest.main()
