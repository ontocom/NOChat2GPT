#!/usr/bin/env python3
"""Assert control A and B share byte-identical checker and answer key."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "catalog" / "001-control-a-pure-math"
B = ROOT / "catalog" / "002-control-b-token-claim"


def main() -> int:
    for name in ("verify.py", "answer.json"):
        left = (A / name).read_bytes()
        right = (B / name).read_bytes()
        if left != right:
            print(f"FAIL: {name} differs between control A and B")
            return 1
    print("PASS: control A and B checkers and answer keys are identical")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
