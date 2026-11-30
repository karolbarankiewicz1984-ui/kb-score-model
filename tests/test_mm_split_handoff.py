"""Offline tests of the exact inert split-audit workflow scripts."""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/mm-split-audit-candidate.yml"

def run_block(marker):
    lines = WORKFLOW.read_text(encoding="utf-8").splitlines()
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
            "audit_at.txt": "2026-11-29T00:00:00+00:00",
            "forecast_day.txt": "2026-11-29",
            "verified_results.json": "[]",
            "verified_events.json": "[]",
        }
        self.env = dict(os.environ, GITHUB_ENV=str(self.root / "env"), GITHUB_OUTPUT=str(self.root / "output"))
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
        self.files["audit_at.txt"] = "2026-11-28T22:00:00+00:00"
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

if __name__ == "__main__":
    unittest.main()
