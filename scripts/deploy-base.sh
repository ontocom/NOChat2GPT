#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
NETWORK="${1:-}"

if [[ -f "$ROOT/.env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source "$ROOT/.env"
  set +a
fi

case "$NETWORK" in
  sepolia)
    RPC_URL="${BASE_SEPOLIA_RPC_URL:-https://sepolia.base.org}"
    CHAIN_ID=84532
    ;;
  mainnet)
    RPC_URL="${BASE_MAINNET_RPC_URL:-https://mainnet.base.org}"
    CHAIN_ID=8453
    ;;
  *)
    echo "usage: scripts/deploy-base.sh sepolia|mainnet" >&2
    exit 1
    ;;
esac

: "${PRIVATE_KEY:?set PRIVATE_KEY in .env}"
: "${SIGNER_ADDRESS:?set SIGNER_ADDRESS in .env}"

if [[ "$PRIVATE_KEY" != 0x* ]]; then
  PRIVATE_KEY="0x$PRIVATE_KEY"
fi
export PRIVATE_KEY
export SIGNER_ADDRESS

if [[ "$SIGNER_ADDRESS" == "0xYOUR_SIGNER_ADDRESS" || "$PRIVATE_KEY" == "0xYOUR_DEPLOYER_PRIVATE_KEY" ]]; then
  echo "fill PRIVATE_KEY and SIGNER_ADDRESS in .env before deploying" >&2
  exit 1
fi

echo "Deploying CHATGPT to chain $CHAIN_ID"
cd "$ROOT/contracts"
forge script script/Deploy.s.sol:Deploy --rpc-url "$RPC_URL" --broadcast --chain-id "$CHAIN_ID"
