#!/usr/bin/env python3
"""Local dry-run: verify, generate a prize key, sign a claim voucher, issue once."""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

from eth_account import Account

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from payout.eip712 import verify_claim_signature  # noqa: E402
from payout.release import issue_prize_voucher  # noqa: E402
from verifiers.dispatch import verify_submission  # noqa: E402

CHAIN_ID = 84532
CONTRACT = "0x0000000000000000000000000000000000000001"


def main() -> int:
    submission = ROOT / "submissions" / "examples" / "002-control-b-token-claim" / "pass"
    result = verify_submission(submission)
    if not result["ok"]:
        print("FAIL: example submission did not verify")
        print(json.dumps(result, indent=2))
        return 1

    signer = Account.create()
    proof_hash = result["proof_hash"]

    with tempfile.TemporaryDirectory() as tmp:
        ledger = Path(tmp) / "claimed.json"
        issued = issue_prize_voucher(
            proof_hash=proof_hash,
            signer_private_key=signer.key.hex(),
            chain_id=CHAIN_ID,
            verifying_contract=CONTRACT,
            ledger_path=ledger,
        )
        if not verify_claim_signature(
            issued["claim_signature"],
            issued["prize_address"],
            proof_hash,
            CHAIN_ID,
            CONTRACT,
            signer.address,
        ):
            print("FAIL: valid voucher was rejected")
            return 1

        recovered = Account.from_key(issued["prize_private_key"]).address
        if recovered.lower() != issued["prize_address"].lower():
            print("FAIL: issued private key does not match prize address")
            return 1

        try:
            issue_prize_voucher(
                proof_hash=proof_hash,
                signer_private_key=signer.key.hex(),
                chain_id=CHAIN_ID,
                verifying_contract=CONTRACT,
                ledger_path=ledger,
            )
            print("FAIL: duplicate proof_hash was issued twice")
            return 1
        except RuntimeError:
            pass

        forged = Account.create()
        other = issue_prize_voucher(
            proof_hash="0x" + "11" * 32,
            signer_private_key=forged.key.hex(),
            chain_id=CHAIN_ID,
            verifying_contract=CONTRACT,
            ledger_path=Path(tmp) / "claimed-forged.json",
        )
        if verify_claim_signature(
            other["claim_signature"],
            other["prize_address"],
            other["proof_hash"],
            CHAIN_ID,
            CONTRACT,
            signer.address,
        ):
            print("FAIL: forged voucher was accepted")
            return 1

    print("PASS")
    print("simulation: generate prize key, sign claim voucher, reject duplicate issue")
    print(f"proof_hash: {proof_hash}")
    print(f"signer: {signer.address}")
    print(f"prize_address: {issued['prize_address']}")
    print("prize_private_key: SIMULATED_NOT_A_REAL_KEY")
    print("claim_voucher: issued")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
