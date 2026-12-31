#!/usr/bin/env python3
"""Shared checker for control problems A and B. Keep this file byte-identical."""

from __future__ import annotations

import json
import sys
from pathlib import Path

# Standard answer: unique integers x < y solving x + y = 20 and x * y = 96.
STANDARD_ANSWER = {"x": 8, "y": 12}


def fail(message: str) -> int:
    print(f"FAIL: {message}")
    return 1


def main() -> int:
    if len(sys.argv) != 2:
        return fail("usage: verify.py <submission_dir>")

    submission_dir = Path(sys.argv[1])
    answer_path = submission_dir / "answer.json"
    if not answer_path.is_file():
        return fail("missing answer.json")

    try:
        payload = json.loads(answer_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return fail("answer.json is not valid JSON")

    if not isinstance(payload, dict):
        return fail("answer.json must be an object")

    x = payload.get("x")
    y = payload.get("y")
    if not isinstance(x, int) or not isinstance(y, int) or isinstance(x, bool) or isinstance(y, bool):
        return fail("x and y must be integers")
    if x >= y:
        return fail("require x < y")
    if x + y != 20 or x * y != 96:
        return fail("values do not satisfy x + y = 20 and x * y = 96")
    if {"x": x, "y": y} != STANDARD_ANSWER:
        return fail("answer does not match the standard solution")

    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
