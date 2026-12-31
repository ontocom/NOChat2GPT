#!/usr/bin/env python3
"""Unit tests for keccak256 work_id encoding and 1:1 bindings."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from payout.work_id import (  # noqa: E402
    CHATGPT_SUPPLY,
    CHATGPT_TOKEN,
    bind_work_id,
    canonical_payload,
    claim_key_from_work_id,
    keccak256,
    normalize_artifact_bytes,
    proof_hash_from_work_id,
    token_id_from_work_id,
    work_id_bytes,
    work_id_from_token_id,
    work_id_hex,
)


ARTIFACT = b"theorem fact_five : fact 5 = 120 := rfl\n"
PROBLEM = "004-lean-factorial"
STATEMENT = "Lean Factorial Computation"


class WorkIdTests(unittest.TestCase):
    def test_keccak256_empty_vector(self) -> None:
        self.assertEqual(
            keccak256(b"").hex(),
            "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470",
        )

    def test_work_id_is_32_bytes_and_deterministic(self) -> None:
        first = work_id_bytes(PROBLEM, STATEMENT, ARTIFACT)
        second = work_id_bytes(PROBLEM, STATEMENT, ARTIFACT)
        self.assertEqual(len(first), 32)
        self.assertEqual(first, second)
        self.assertEqual(work_id_hex(PROBLEM, STATEMENT, ARTIFACT), "0x" + first.hex())
        self.assertEqual(first, keccak256(canonical_payload(PROBLEM, STATEMENT, ARTIFACT)))

    def test_normalization_is_stable(self) -> None:
        lf = work_id_bytes(PROBLEM, STATEMENT, b"line1\nline2\n")
        crlf = work_id_bytes(PROBLEM, "  Lean Factorial Computation  ", b"line1\r\nline2\r\n")
        self.assertEqual(lf, crlf)
        self.assertEqual(normalize_artifact_bytes(b"a\r\nb"), b"a\nb")

    def test_distinct_artifacts_diverge(self) -> None:
        left = work_id_bytes(PROBLEM, STATEMENT, ARTIFACT)
        right = work_id_bytes(PROBLEM, STATEMENT, ARTIFACT + b" ")
        other_problem = work_id_bytes("005-policy-boundary-lean", STATEMENT, ARTIFACT)
        self.assertNotEqual(left, right)
        self.assertNotEqual(left, other_problem)

    def test_token_id_maps_one_to_one(self) -> None:
        digest = work_id_bytes(PROBLEM, STATEMENT, ARTIFACT)
        token_id = token_id_from_work_id(digest)
        self.assertEqual(token_id, int.from_bytes(digest, "big"))
        self.assertEqual(work_id_from_token_id(token_id), digest)
        self.assertEqual(token_id_from_work_id(work_id_from_token_id(0)), 0)
        self.assertEqual(token_id_from_work_id(work_id_from_token_id(2**256 - 1)), 2**256 - 1)
        self.assertLess(token_id, 2**256)

    def test_proof_hash_is_the_same_32_bytes(self) -> None:
        digest = work_id_bytes(PROBLEM, STATEMENT, ARTIFACT)
        proof_hash = proof_hash_from_work_id(digest)
        self.assertEqual(proof_hash, "0x" + digest.hex())
        self.assertEqual(len(proof_hash), 66)
        self.assertEqual(int(proof_hash, 16), token_id_from_work_id(digest))

    def test_optional_claim_key_binds_recipient(self) -> None:
        digest = work_id_bytes(PROBLEM, STATEMENT, ARTIFACT)
        recipient = "0x990511843f2aEd8161fD0911055d947AACa44B51"
        other = "0x0000000000000000000000000000000000000001"
        key = claim_key_from_work_id(digest, recipient)
        self.assertEqual(len(key), 32)
        self.assertEqual(key, claim_key_from_work_id(digest, recipient.lower()))
        self.assertNotEqual(key, claim_key_from_work_id(digest, other))
        self.assertNotEqual(key, digest)

    def test_bind_work_id_exposes_three_spaces(self) -> None:
        bound = bind_work_id(
            PROBLEM,
            STATEMENT,
            ARTIFACT,
            recipient="0x990511843f2aEd8161fD0911055d947AACa44B51",
        )
        digest = work_id_bytes(PROBLEM, STATEMENT, ARTIFACT)
        self.assertEqual(bound["work_id"], "0x" + digest.hex())
        self.assertEqual(bound["proof_hash"], bound["work_id"])
        self.assertEqual(int(bound["token_id"]), token_id_from_work_id(digest))
        self.assertEqual(bound["certificate_token_id"], bound["token_id"])
        self.assertEqual(bound["token_contract"], CHATGPT_TOKEN)
        self.assertEqual(CHATGPT_SUPPLY, 2**256 - 1)
        self.assertTrue(bound["claim_key"].startswith("0x"))
        self.assertEqual(len(bound["claim_key"]), 66)

    def test_empty_fields_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            work_id_bytes("  ", STATEMENT, ARTIFACT)
        with self.assertRaises(ValueError):
            work_id_bytes(PROBLEM, "", ARTIFACT)


if __name__ == "__main__":
    unittest.main()
