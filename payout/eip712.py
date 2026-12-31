"""EIP-712 helpers matching OnlyChatGTP.sol Claim(address,bytes32)."""

from __future__ import annotations

from eth_account import Account
from eth_account.messages import encode_typed_data

DOMAIN_NAME = "CHATGPT"
DOMAIN_VERSION = "1"


def normalize_proof_hash(proof_hash: str) -> str:
    value = proof_hash.lower()
    if not value.startswith("0x"):
        value = "0x" + value
    if len(value) != 66:
        raise ValueError("proof_hash must be 32 bytes")
    return value


def typed_claim(recipient: str, proof_hash: str, chain_id: int, verifying_contract: str) -> dict:
    return {
        "types": {
            "EIP712Domain": [
                {"name": "name", "type": "string"},
                {"name": "version", "type": "string"},
                {"name": "chainId", "type": "uint256"},
                {"name": "verifyingContract", "type": "address"},
            ],
            "Claim": [
                {"name": "recipient", "type": "address"},
                {"name": "proofHash", "type": "bytes32"},
            ],
        },
        "primaryType": "Claim",
        "domain": {
            "name": DOMAIN_NAME,
            "version": DOMAIN_VERSION,
            "chainId": chain_id,
            "verifyingContract": verifying_contract,
        },
        "message": {
            "recipient": recipient,
            "proofHash": normalize_proof_hash(proof_hash),
        },
    }


def sign_claim(
    private_key: str,
    recipient: str,
    proof_hash: str,
    chain_id: int,
    verifying_contract: str,
) -> str:
    signable = encode_typed_data(full_message=typed_claim(recipient, proof_hash, chain_id, verifying_contract))
    signed = Account.sign_message(signable, private_key=private_key)
    return signed.signature.hex() if signed.signature.hex().startswith("0x") else "0x" + signed.signature.hex()


def recover_claim_signer(
    signature: str,
    recipient: str,
    proof_hash: str,
    chain_id: int,
    verifying_contract: str,
) -> str:
    signable = encode_typed_data(full_message=typed_claim(recipient, proof_hash, chain_id, verifying_contract))
    return Account.recover_message(signable, signature=signature)


def verify_claim_signature(
    signature: str,
    recipient: str,
    proof_hash: str,
    chain_id: int,
    verifying_contract: str,
    expected_signer: str,
) -> bool:
    recovered = recover_claim_signer(signature, recipient, proof_hash, chain_id, verifying_contract)
    return recovered.lower() == expected_signer.lower()
