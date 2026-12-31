#!/usr/bin/env python3
"""Issue a prize wallet key and a claim voucher. No on-chain transfer is sent."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from eth_account import Account

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from payout.eip712 import sign_claim, verify_claim_signature  # noqa: E402

DEFAULT_LEDGER = ROOT / "payout" / "state" / "claimed.json"
PLACEHOLDER_CONTRACT = "0x0000000000000000000000000000000000000001"


def reward_allows_payout(reward: dict) -> bool:
    payout = str(reward.get("payout") or "none").lower()
    amount = str(reward.get("amount") or "0")
    return payout not in {"", "none"} and amount not in {"", "0"}


def load_json(path: Path) -> dict:
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def normalize_key(private_key: str) -> str:
    return private_key if private_key.startswith("0x") else "0x" + private_key


def issue_prize_voucher(
    *,
    proof_hash: str,
    signer_private_key: str,
    chain_id: int,
    verifying_contract: str,
    ledger_path: Path,
) -> dict:
    signer_private_key = normalize_key(signer_private_key)
    signer = Account.from_key(signer_private_key)
    prize = Account.create()
    prize_key = normalize_key(prize.key.hex())
    signature = sign_claim(
        signer_private_key,
        prize.address,
        proof_hash,
        chain_id,
        verifying_contract,
    )
    if not verify_claim_signature(
        signature,
        prize.address,
        proof_hash,
        chain_id,
        verifying_contract,
        signer.address,
    ):
        raise PermissionError("issued voucher failed local signature check")

    ledger = load_json(ledger_path)
    claimed = ledger.setdefault("claimed", {})
    key = proof_hash.lower()
    if claimed.get(key):
        raise RuntimeError(f"proof_hash already issued: {proof_hash}")

    claimed[key] = {
        "prize_address": prize.address,
        "issued": True,
    }
    save_json(ledger_path, ledger)
    return {
        "ok": True,
        "proof_hash": proof_hash,
        "prize_address": prize.address,
        "prize_private_key": prize_key,
        "claim_signature": signature,
        "chain_id": chain_id,
        "verifying_contract": verifying_contract,
        "claim_function": "claim(address recipient, bytes32 proofHash, bytes signature)",
        "note": "Send the prize private key and claim voucher. The recipient decides whether to claim. Each proof_hash is issued once.",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Issue a prize key and claim voucher after verification")
    parser.add_argument("--proof-hash", required=True)
    parser.add_argument("--signer-key", default=os.environ.get("SIGNER_PRIVATE_KEY"))
    parser.add_argument("--chain-id", type=int, default=int(os.environ.get("CHAIN_ID", "84532")))
    parser.add_argument(
        "--contract",
        default=os.environ.get("VERIFYING_CONTRACT", "0x0000000000000000000000000000000000000001"),
    )
    parser.add_argument("--ledger", type=Path, default=DEFAULT_LEDGER)
    args = parser.parse_args(argv)

    if not args.signer_key:
        parser.error("missing --signer-key or SIGNER_PRIVATE_KEY; use payout/simulate.py for a dry run")

    try:
        result = issue_prize_voucher(
            proof_hash=args.proof_hash,
            signer_private_key=args.signer_key,
            chain_id=args.chain_id,
            verifying_contract=args.contract,
            ledger_path=args.ledger,
        )
    except Exception as exc:
        print(f"FAIL: {exc}")
        return 1

    print("PASS")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
