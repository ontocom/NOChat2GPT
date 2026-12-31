#!/usr/bin/env python3
"""Acceptance checks for examples, tampering, payout simulation, and controls."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from verifiers.dispatch import verify_submission  # noqa: E402


class AcceptanceTests(unittest.TestCase):
    def test_passing_examples(self) -> None:
        for problem in (
            "001-control-a-pure-math",
            "002-control-b-token-claim",
            "003-open-text-puzzle",
            "004-lean-factorial",
            "005-policy-boundary-lean",
            "006-daily-action-eat-lean",
        ):
            result = verify_submission(ROOT / "submissions" / "examples" / problem / "pass")
            if "lean" in problem and result.get("skipped"):
                self.skipTest("Lean toolchain is not installed")
            self.assertTrue(result["ok"], result)

    def test_failing_examples(self) -> None:
        for problem in (
            "001-control-a-pure-math",
            "002-control-b-token-claim",
            "003-open-text-puzzle",
            "004-lean-factorial",
            "005-policy-boundary-lean",
            "006-daily-action-eat-lean",
        ):
            result = verify_submission(ROOT / "submissions" / "examples" / problem / "fail")
            self.assertFalse(result["ok"], result)

    def test_tampered_pass_is_rejected(self) -> None:
        source = ROOT / "submissions" / "examples" / "001-control-a-pure-math" / "pass"
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            (target / "submission.json").write_text((source / "submission.json").read_text(encoding="utf-8"), encoding="utf-8")
            (target / "answer.json").write_text(json.dumps({"x": 8, "y": 13}), encoding="utf-8")
            result = verify_submission(target)
            self.assertFalse(result["ok"], result)

    def test_control_summaries_differ(self) -> None:
        a = verify_submission(ROOT / "submissions" / "examples" / "001-control-a-pure-math" / "pass")
        b = verify_submission(ROOT / "submissions" / "examples" / "002-control-b-token-claim" / "pass")
        self.assertEqual(a["summary"], "PASS")
        self.assertIn("voucher", b["summary"])

    def test_dispatch_cli_examples(self) -> None:
        completed = subprocess.run(
            [sys.executable, str(ROOT / "verifiers" / "dispatch.py"), "--all-examples"],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)

    def test_work_id_encoding(self) -> None:
        completed = subprocess.run(
            [sys.executable, str(ROOT / "tests" / "test_work_id.py")],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)

    def test_payout_simulation(self) -> None:
        completed = subprocess.run(
            [sys.executable, str(ROOT / "payout" / "simulate.py")],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertIn("PASS", completed.stdout)

    def test_control_a_does_not_issue_voucher(self) -> None:
        completed = subprocess.run(
            [
                sys.executable,
                str(ROOT / "payout" / "issue.py"),
                "--submission",
                str(ROOT / "submissions" / "examples" / "001-control-a-pure-math" / "pass"),
                "--signer-key",
                "0x" + "11" * 32,
                "--allow-placeholder",
                "--ledger",
                str(ROOT / "payout" / "state" / "claimed.test-control-a.json"),
            ],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertIn("does not issue", completed.stdout)


if __name__ == "__main__":
    unittest.main()
