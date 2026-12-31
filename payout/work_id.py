"""Deterministic keccak256 work_id for verified catalog artifacts.

See docs/WORK_ID_SPEC.md. The 32-byte work_id is the same value used as
OnlyChatGTP.proofHash, as an optional claim-key binding, and as the
OnlyChatGTPCertificate tokenId.
"""

from __future__ import annotations

import argparse
import unicodedata
from pathlib import Path

WORK_ID_DOMAIN = b"NOChat2GPT/work_id/v1"
CLAIM_KEY_DOMAIN = b"NOChat2GPT/claim_key/v1"
CHATGPT_TOKEN = "0xDDe877e87c47bd01d8327E2ad08B131d4Fb33913"
CHATGPT_CHAIN = "Base Mainnet"
CHATGPT_CHAIN_ID = 8453
CHATGPT_SUPPLY = 2**256 - 1
WORK_ID_BYTES = 32


def keccak256(data: bytes) -> bytes:
    """Return the 32-byte Ethereum keccak256 digest of ``data``."""
    try:
        from eth_hash.auto import keccak

        digest = keccak(data)
    except ImportError:
        from Crypto.Hash import keccak as keccak_mod

        digest = keccak_mod.new(digest_bits=256, data=data).digest()
    if len(digest) != WORK_ID_BYTES:
        raise RuntimeError("keccak256 must return 32 bytes")
    return digest


def normalize_text(text: str) -> str:
    """NFC-normalize text and strip leading/trailing Unicode whitespace."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    return unicodedata.normalize("NFC", text).strip()


def normalize_artifact_bytes(data: bytes) -> bytes:
    """Canonicalize artifact bytes.

    Valid UTF-8 is NFC-normalized and rewritten with LF newlines. Other
    payloads are returned unchanged so binary artifacts stay bit-identical.
    """
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("artifact must be bytes")
    raw = bytes(data)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw
    normalized = unicodedata.normalize("NFC", text).replace("\r\n", "\n").replace("\r", "\n")
    return normalized.encode("utf-8")


def _u32be(length: int) -> bytes:
    if length < 0 or length > 0xFFFFFFFF:
        raise ValueError("field is too large for canonical encoding")
    return length.to_bytes(4, "big")


def canonical_payload(problem_id: str, statement: str, artifact: bytes) -> bytes:
    """Encode problem_id, statement/title, and artifact bytes as one payload.

    Layout (all integers big-endian):

        domain || 0x00
        || u32(len(problem_id_utf8)) || problem_id_utf8
        || u32(len(statement_utf8))  || statement_utf8
        || u32(len(artifact))        || artifact
    """
    problem = normalize_text(problem_id).encode("utf-8")
    title = normalize_text(statement).encode("utf-8")
    body = normalize_artifact_bytes(artifact)
    if not problem:
        raise ValueError("problem_id must be non-empty")
    if not title:
        raise ValueError("statement/title must be non-empty")
    return b"".join(
        (
            WORK_ID_DOMAIN,
            b"\x00",
            _u32be(len(problem)),
            problem,
            _u32be(len(title)),
            title,
            _u32be(len(body)),
            body,
        )
    )


def work_id_bytes(problem_id: str, statement: str, artifact: bytes) -> bytes:
    """Return work_id = keccak256(canonical_payload(...)) as 32 bytes."""
    return keccak256(canonical_payload(problem_id, statement, artifact))


def work_id_hex(problem_id: str, statement: str, artifact: bytes) -> str:
    """Return work_id as a 0x-prefixed 32-byte hex string."""
    return "0x" + work_id_bytes(problem_id, statement, artifact).hex()


def parse_work_id(work_id: bytes | str) -> bytes:
    """Parse a 32-byte work_id from bytes or hex."""
    if isinstance(work_id, bytes):
        if len(work_id) != WORK_ID_BYTES:
            raise ValueError("work_id must be 32 bytes")
        return work_id
    value = work_id.lower().strip()
    if value.startswith("0x"):
        value = value[2:]
    if len(value) != 64:
        raise ValueError("work_id hex must be 32 bytes")
    try:
        parsed = bytes.fromhex(value)
    except ValueError as exc:
        raise ValueError("work_id hex is invalid") from exc
    if len(parsed) != WORK_ID_BYTES:
        raise ValueError("work_id must be 32 bytes")
    return parsed


def token_id_from_work_id(work_id: bytes | str) -> int:
    """Map work_id 1:1 onto ERC-721 tokenId = uint256(work_id)."""
    return int.from_bytes(parse_work_id(work_id), "big")


def proof_hash_from_work_id(work_id: bytes | str) -> str:
    """Map work_id 1:1 onto OnlyChatGTP.proofHash (same 32 bytes)."""
    return "0x" + parse_work_id(work_id).hex()


def work_id_from_token_id(token_id: int) -> bytes:
    """Invert tokenId = uint256(work_id)."""
    if not isinstance(token_id, int) or token_id < 0 or token_id >= 2**256:
        raise ValueError("token_id must be a uint256")
    return token_id.to_bytes(WORK_ID_BYTES, "big")


def _normalize_address(recipient: str) -> bytes:
    value = recipient.lower().strip()
    if value.startswith("0x"):
        value = value[2:]
    if len(value) != 40:
        raise ValueError("recipient must be a 20-byte address")
    try:
        parsed = bytes.fromhex(value)
    except ValueError as exc:
        raise ValueError("recipient address is invalid") from exc
    if len(parsed) != 20:
        raise ValueError("recipient must be a 20-byte address")
    return parsed


def claim_key_from_work_id(work_id: bytes | str, recipient: str) -> bytes:
    """Optional deterministic claim-key binding: keccak256(domain || work_id || recipient)."""
    return keccak256(CLAIM_KEY_DOMAIN + b"\x00" + parse_work_id(work_id) + _normalize_address(recipient))


def bind_work_id(problem_id: str, statement: str, artifact: bytes, recipient: str | None = None) -> dict:
    """Compute work_id and its 1:1 bindings across claim, voucher, and certificate spaces."""
    digest = work_id_bytes(problem_id, statement, artifact)
    hex_id = "0x" + digest.hex()
    payload = {
        "work_id": hex_id,
        "work_id_bytes": WORK_ID_BYTES,
        "proof_hash": proof_hash_from_work_id(digest),
        "token_id": str(token_id_from_work_id(digest)),
        "token": "CHATGPT",
        "token_contract": CHATGPT_TOKEN,
        "chain": CHATGPT_CHAIN,
        "chain_id": CHATGPT_CHAIN_ID,
        "claim_amount": "1",
        "certificate": "OnlyChatGTPCertificate",
        "certificate_token_id": str(token_id_from_work_id(digest)),
    }
    if recipient:
        payload["recipient"] = recipient
        payload["claim_key"] = "0x" + claim_key_from_work_id(digest, recipient).hex()
    return payload


def work_id_from_file(problem_id: str, statement: str, artifact_path: Path) -> bytes:
    return work_id_bytes(problem_id, statement, artifact_path.read_bytes())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compute a keccak256 work_id for a verified artifact")
    parser.add_argument("--problem-id", required=True)
    parser.add_argument("--statement", required=True, help="Problem statement or title")
    parser.add_argument("--artifact", type=Path, required=True, help="Verified submission artifact file")
    parser.add_argument("--recipient", help="Optional claim recipient for claim-key binding")
    args = parser.parse_args(argv)

    if not args.artifact.is_file():
        parser.error(f"artifact not found: {args.artifact}")

    bound = bind_work_id(
        args.problem_id,
        args.statement,
        args.artifact.read_bytes(),
        recipient=args.recipient,
    )
    print(bound["work_id"])
    print(f"proof_hash: {bound['proof_hash']}")
    print(f"token_id: {bound['token_id']}")
    if bound.get("claim_key"):
        print(f"claim_key: {bound['claim_key']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
