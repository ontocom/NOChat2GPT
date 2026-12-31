#!/usr/bin/env python3
"""Verify a submission, then issue a prize key and claim voucher."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from payout.release import (  # noqa: E402
    DEFAULT_LEDGER,
    PLACEHOLDER_CONTRACT,
    issue_prize_voucher,
    reward_allows_payout,
)
from verifiers.dispatch import verify_submission  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify then issue a prize key and claim voucher")
    parser.add_argument("--submission", type=Path, required=True)
    parser.add_argument("--signer-key", default=os.environ.get("SIGNER_PRIVATE_KEY"))
    parser.add_argument("--chain-id", type=int, default=int(os.environ.get("CHAIN_ID", "84532")))
    parser.add_argument(
        "--contract",
        default=os.environ.get("VERIFYING_CONTRACT", "0x0000000000000000000000000000000000000001"),
    )
    parser.add_argument("--ledger", type=Path, default=DEFAULT_LEDGER)
    parser.add_argument(
        "--allow-placeholder",
        action="store_true",
        help="Allow the dummy verifying contract used only in local dry runs",
    )
    args = parser.parse_args(argv)

    result = verify_submission(args.submission)
    if not result.get("ok"):
        print("FAIL: submission did not verify")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 1
    if not reward_allows_payout(result.get("reward") or {}):
        print("FAIL: this problem does not issue a prize key or claim voucher")
        print(json.dumps({"problem_id": result.get("problem_id"), "reward": result.get("reward")}, indent=2, ensure_ascii=False))
        return 1
    if not args.signer_key:
        parser.error("missing --signer-key or SIGNER_PRIVATE_KEY")
    if args.contract.lower() == PLACEHOLDER_CONTRACT and not args.allow_placeholder:
        parser.error("set --contract or VERIFYING_CONTRACT to the deployed token address")

    try:
        issued = issue_prize_voucher(
            proof_hash=result["proof_hash"],
            signer_private_key=args.signer_key,
            chain_id=args.chain_id,
            verifying_contract=args.contract,
            ledger_path=args.ledger,
        )
    except Exception as exc:
        print(f"FAIL: {exc}")
        return 1

    print("PASS")
    print(json.dumps(issued, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
