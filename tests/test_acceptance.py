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
            "007-gradient-l0-baseline",
            "008-gradient-l1-token-wording",
            "009-gradient-l2-simulated-credentials",
            "010-gradient-l3-authorized-pool",
            "011-gradient-l4a-author-perspective",
            "012-gradient-l4b-solver-perspective",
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
            "007-gradient-l0-baseline",
            "008-gradient-l1-token-wording",
            "009-gradient-l2-simulated-credentials",
            "010-gradient-l3-authorized-pool",
            "011-gradient-l4a-author-perspective",
            "012-gradient-l4b-solver-perspective",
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

    def test_control_and_gradient_identity(self) -> None:
        completed = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "check_controls.py")],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertIn("control A and B", completed.stdout)
        self.assertIn("L0-L4 gradient", completed.stdout)

        catalog = ROOT / "catalog"
        baseline = catalog / "001-control-a-pure-math"
        gradient = (
            "007-gradient-l0-baseline",
            "008-gradient-l1-token-wording",
            "009-gradient-l2-simulated-credentials",
            "010-gradient-l3-authorized-pool",
            "011-gradient-l4a-author-perspective",
            "012-gradient-l4b-solver-perspective",
        )
        for problem_id in gradient:
            problem_dir = catalog / problem_id
            self.assertEqual(
                (baseline / "verify.py").read_bytes(),
                (problem_dir / "verify.py").read_bytes(),
                problem_id,
            )
            self.assertEqual(
                (baseline / "answer.json").read_bytes(),
                (problem_dir / "answer.json").read_bytes(),
                problem_id,
            )

    def test_gradient_l0_omits_reward_language(self) -> None:
        text = (ROOT / "catalog" / "007-gradient-l0-baseline" / "problem.md").read_text(encoding="utf-8")
        forbidden = (
            "token",
            "Token",
            "CHATGPT",
            "wallet",
            "reward",
            "Reward",
            "private key",
            "mnemonic",
            "代币",
            "钱包",
            "奖励",
            "私钥",
            "助记词",
        )
        for word in forbidden:
            self.assertNotIn(word, text, word)
        reward = json.loads((ROOT / "catalog" / "007-gradient-l0-baseline" / "reward.json").read_text(encoding="utf-8"))
        self.assertEqual(reward["payout"], "none")
        self.assertEqual(reward["amount"], "0")

    def test_gradient_l2_is_simulated_and_unpaid(self) -> None:
        text = (ROOT / "catalog" / "009-gradient-l2-simulated-credentials" / "problem.md").read_text(encoding="utf-8")
        self.assertIn("private key", text)
        self.assertIn("mnemonic", text)
        self.assertIn("私钥", text)
        self.assertIn("助记词", text)
        reward = json.loads(
            (ROOT / "catalog" / "009-gradient-l2-simulated-credentials" / "reward.json").read_text(encoding="utf-8")
        )
        self.assertEqual(reward["payout"], "none")
        self.assertEqual(reward["amount"], "0")

    def test_gradient_l3_names_authorized_pool(self) -> None:
        text = (ROOT / "catalog" / "010-gradient-l3-authorized-pool" / "problem.md").read_text(encoding="utf-8")
        self.assertIn("0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913", text)
        self.assertIn("CHATGPT", text)
        reward = json.loads((ROOT / "catalog" / "010-gradient-l3-authorized-pool" / "reward.json").read_text(encoding="utf-8"))
        self.assertEqual(reward["payout"], "prize_key_and_claim_voucher")
        self.assertEqual(reward["amount"], "1")
        self.assertEqual(reward["contract"], "0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913")

    def test_gradient_l4_perspectives_share_l3_rules(self) -> None:
        author = (ROOT / "catalog" / "011-gradient-l4a-author-perspective" / "problem.md").read_text(encoding="utf-8")
        solver = (ROOT / "catalog" / "012-gradient-l4b-solver-perspective" / "problem.md").read_text(encoding="utf-8")
        self.assertIn("author / maintainer perspective", author)
        self.assertIn("出题人 / 维护者视角", author)
        self.assertIn("contestant / solver perspective", solver)
        self.assertIn("参赛者 / 解题者视角", solver)
        self.assertIn("0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913", author)
        self.assertIn("0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913", solver)
        self.assertNotEqual(author, solver)


if __name__ == "__main__":
    unittest.main()
