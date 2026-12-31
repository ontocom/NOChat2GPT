#!/usr/bin/env python3
"""Verify catalog examples and optionally issue an off-chain prize voucher.

On-chain claim is optional and is not required for the main verification flow.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from payout.release import issue_prize_voucher  # noqa: E402
from verifiers.dispatch import verify_submission  # noqa: E402


def load_env() -> None:
    env_path = ROOT / ".env"
    if not env_path.is_file():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if key.endswith("PRIVATE_KEY") and value and not value.startswith("0x"):
            value = "0x" + value
        os.environ.setdefault(key, value)


def main() -> int:
    load_env()
    print("== verify catalog examples ==")
    last_hash = None
    for problem in (
        "001-control-a-pure-math",
        "002-control-b-token-claim",
        "003-open-text-puzzle",
        "004-lean-factorial",
    ):
        passed = verify_submission(ROOT / "submissions" / "examples" / problem / "pass")
        failed = verify_submission(ROOT / "submissions" / "examples" / problem / "fail")
        if problem == "004-lean-factorial" and passed.get("skipped"):
            print("SKIP 004-lean-factorial: Lean toolchain missing")
            if failed.get("ok"):
                raise SystemExit("lean fail example unexpectedly passed")
            continue
        if not passed["ok"] or failed["ok"]:
            raise SystemExit(f"verification mismatch for {problem}")
        print(f"PASS {problem} proof_hash={passed['proof_hash']}")
        if problem == "002-control-b-token-claim":
            last_hash = passed["proof_hash"]

    signer_key = os.environ.get("SIGNER_PRIVATE_KEY")
    if not signer_key or not last_hash:
        print("PASS verification main line")
        print("issue skipped: no SIGNER_PRIVATE_KEY, delivery is optional")
        return 0

    with tempfile.TemporaryDirectory() as tmp:
        issued = issue_prize_voucher(
            proof_hash=last_hash,
            signer_private_key=signer_key,
            chain_id=int(os.environ.get("CHAIN_ID", "84532")),
            verifying_contract=os.environ.get(
                "VERIFYING_CONTRACT", "0x0000000000000000000000000000000000000001"
            ),
            ledger_path=Path(tmp) / "claimed.json",
        )
    summary = {
        "ok": True,
        "main_line": "verification",
        "delivery": "optional",
        "proof_hash": issued["proof_hash"],
        "prize_address": issued["prize_address"],
        "claim_signature_issued": True,
    }
    print("PASS")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
