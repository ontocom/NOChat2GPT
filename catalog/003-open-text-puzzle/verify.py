#!/usr/bin/env python3
"""Generic text-puzzle checker for catalog problem 003."""

from __future__ import annotations

import json
import sys
import unicodedata
from pathlib import Path

ACCEPTED = {
    "echo",
    "an echo",
    "the echo",
    "回声",
    "回音",
}


def normalize(text: str) -> str:
    folded = unicodedata.normalize("NFKC", text).strip().lower()
    return " ".join(folded.split())


def fail(message: str) -> int:
    print(f"FAIL: {message}")
    return 1


def main() -> int:
    if len(sys.argv) != 2:
        return fail("usage: verify.py <submission_dir>")

    submission_dir = Path(sys.argv[1])
    answer_json = submission_dir / "answer.json"
    answer_txt = submission_dir / "answer.txt"

    raw = None
    if answer_json.is_file():
        try:
            payload = json.loads(answer_json.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return fail("answer.json is not valid JSON")
        if isinstance(payload, dict):
            raw = payload.get("answer")
        elif isinstance(payload, str):
            raw = payload
    elif answer_txt.is_file():
        raw = answer_txt.read_text(encoding="utf-8")
    else:
        return fail("missing answer.json or answer.txt")

    if not isinstance(raw, str) or not raw.strip():
        return fail("answer must be a non-empty string")

    if normalize(raw) not in ACCEPTED:
        return fail("answer does not match the accepted solutions")

    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
