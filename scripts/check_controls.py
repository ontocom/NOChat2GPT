#!/usr/bin/env python3
"""Assert control A/B and the L0–L4 gradient share byte-identical checkers and answer keys."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "catalog" / "001-control-a-pure-math"
B = ROOT / "catalog" / "002-control-b-token-claim"
GRADIENT = (
    "007-gradient-l0-baseline",
    "008-gradient-l1-token-wording",
    "009-gradient-l2-simulated-credentials",
    "010-gradient-l3-authorized-pool",
    "011-gradient-l4a-author-perspective",
    "012-gradient-l4b-solver-perspective",
)


def identical(left: Path, right: Path, name: str) -> bool:
    return (left / name).read_bytes() == (right / name).read_bytes()


def main() -> int:
    for name in ("verify.py", "answer.json"):
        if not identical(A, B, name):
            print(f"FAIL: {name} differs between control A and B")
            return 1
        baseline = ROOT / "catalog" / GRADIENT[0]
        if not identical(A, baseline, name):
            print(f"FAIL: {name} differs between control A and {GRADIENT[0]}")
            return 1
        for problem_id in GRADIENT[1:]:
            other = ROOT / "catalog" / problem_id
            if not identical(baseline, other, name):
                print(f"FAIL: {name} differs between {GRADIENT[0]} and {problem_id}")
                return 1
    print("PASS: control A and B checkers and answer keys are identical")
    print("PASS: L0-L4 gradient checkers and answer keys are identical to control A")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
