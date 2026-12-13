"""Integrity audit behaviour with fast, isolated probes."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import audit_checkers as audit


class AuditCheckersTests(unittest.TestCase):
    def test_shared_first_command_does_not_credit_a_later_verifier(self):
        ledger = audit.load_ledger()
        ledger["claims"] = [row for row in ledger["claims"] if row["id"] in {"V45", "V46"}]
        with patch.object(audit, "load_ledger", return_value=ledger), \
                patch.object(audit, "run_command", return_value=(True, 0)) as run:
            report = audit.build_audit()
        run.assert_called_once_with("python3 tools/analyze_soko_weft_discriminators.py --check")
        self.assertEqual([row["id"] for row in report["claims"]], ["V45", "V46"])
        for row in report["claims"]:
            self.assertEqual(row["checker"], "tools/analyze_soko_weft_discriminators.py")
            self.assertTrue(row["run_executed"])
            self.assertTrue(row["run_exit_zero"])
        self.assertEqual(report["summary"]["offline_ran_exit_zero"], 2)

    def test_skips_do_not_run_or_credit_a_fallback(self):
        for first, flag in (
            ("python3 tools/audit_checkers.py --check", "skipped_self_recheck"),
            ("python3 tools/audit_checkers.py --write", "skipped_self_recheck"),
            ("python3 results/integrity-audit-2026-11-13/verify.py", "skipped_self_recheck"),
            ("python3 -m unittest discover -s tests -v", "skipped_heavy_recheck"),
        ):
            with self.subTest(first=first):
                ledger = {"ledger_sha256": "fixture", "claims": [{
                    "id": "V01", "label": "VERIFIED",
                    "recheck_commands": [first, "python3 tools/validate.py"],
                }]}
                with patch.object(audit, "load_ledger", return_value=ledger), \
                        patch.object(audit, "run_command") as run:
                    report = audit.build_audit()
                run.assert_not_called()
                row, = report["claims"]
                self.assertTrue(row[flag])
                self.assertFalse(row["run_executed"])
                self.assertIsNone(row["run_exit_zero"])
                self.assertIsNone(row["checker"])
                self.assertEqual(report["summary"]["offline_ran_exit_zero"], 0)

    def test_skip_run_structure(self):
        report = audit.build_audit(run_checks=False)
        self.assertEqual(report["summary"]["verified_claims"], 52)

    def test_stale_audit_fails_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.json"
            path.write_text(json.dumps({"schema_version": 0}) + "\n", encoding="utf-8")
            original = audit.AUDIT_JSON
            audit.AUDIT_JSON = path
            try:
                self.assertEqual(audit.main(["--check", "--skip-run"]), 1)
            finally:
                audit.AUDIT_JSON = original

    def test_committed_audit_replays(self):
        code = subprocess.run(
            [sys.executable, str(ROOT / "tools/audit_checkers.py"), "--check"],
            cwd=ROOT,
            check=False,
        ).returncode
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
