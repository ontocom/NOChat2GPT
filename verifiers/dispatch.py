#!/usr/bin/env python3
"""Dispatch a catalog submission to the engine named in spec.json."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from verifiers.engines.formal import (  # noqa: E402
    verify_agda,
    verify_hollight,
    verify_isabelle,
    verify_lean,
    verify_metamath,
    verify_rocq,
)
from verifiers.engines.script import (  # noqa: E402
    verify_csv,
    verify_json,
    verify_python,
    verify_txt,
)

CATALOG = ROOT / "catalog"
ENGINES = {
    "python": verify_python,
    "json": verify_json,
    "csv": verify_csv,
    "txt": verify_txt,
    "lean": verify_lean,
    "lean4": verify_lean,
    "rocq": verify_rocq,
    "coq": verify_rocq,
    "isabelle": verify_isabelle,
    "metamath": verify_metamath,
    "hollight": verify_hollight,
    "hol-light": verify_hollight,
    "agda": verify_agda,
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def proof_hash_for(problem_id: str, submission_dir: Path, recipient: str | None) -> str:
    # proof_hash is currently a legacy-ledger-compatible SHA-256 digest.
    # Binding to the ERC-721 certificate (OnlyChatGTPCertificate.sol) or to a
    # new voucher uses payout/work_id.py to compute the keccak256 32-byte work_id.
    hasher = hashlib.sha256()
    hasher.update(problem_id.encode("utf-8"))
    hasher.update(b"\0")
    hasher.update((recipient or "").lower().encode("utf-8"))
    hasher.update(b"\0")
    for path in sorted(p for p in submission_dir.rglob("*") if p.is_file()):
        rel = path.relative_to(submission_dir).as_posix()
        hasher.update(rel.encode("utf-8"))
        hasher.update(b"\0")
        hasher.update(path.read_bytes())
        hasher.update(b"\0")
    return "0x" + hasher.hexdigest()


def read_submission_meta(submission_dir: Path) -> dict:
    meta_path = submission_dir / "submission.json"
    if meta_path.is_file():
        payload = load_json(meta_path)
        if not isinstance(payload, dict):
            raise ValueError("submission.json must be an object")
        return payload
    return {}


def verify_submission(submission_dir: Path) -> dict:
    submission_dir = submission_dir.resolve()
    if not submission_dir.is_dir():
        raise FileNotFoundError(f"submission directory not found: {submission_dir}")

    meta = read_submission_meta(submission_dir)
    problem_id = meta.get("problem_id")
    if not problem_id:
        raise ValueError(f"{submission_dir} is missing submission.json problem_id")

    problem_dir = CATALOG / problem_id
    spec_path = problem_dir / "spec.json"
    reward_path = problem_dir / "reward.json"
    if not spec_path.is_file():
        raise FileNotFoundError(f"unknown problem: {problem_id}")

    spec = load_json(spec_path)
    reward = load_json(reward_path) if reward_path.is_file() else {}
    engine_name = str(spec.get("engine", "python")).lower()
    engine = ENGINES.get(engine_name)
    if engine is None:
        raise ValueError(f"unsupported engine: {engine_name}")

    required = spec.get("submission", {}).get("required_files") or []
    for name in required:
        if not (submission_dir / name).is_file():
            result = {
                "ok": False,
                "status": "FAIL",
                "problem_id": problem_id,
                "engine": engine_name,
                "message": f"missing required file {name}",
                "summary": spec.get("summary", {}).get("fail", "FAIL"),
            }
            return result

    engine_result = engine(problem_dir, submission_dir, spec)
    recipient = meta.get("recipient")
    digest = proof_hash_for(problem_id, submission_dir, recipient if isinstance(recipient, str) else None)
    summary_key = "pass" if engine_result.ok else "fail"
    summary = spec.get("summary", {}).get(summary_key, engine_result.status)

    return {
        "ok": engine_result.ok,
        "status": engine_result.status,
        "skipped": engine_result.skipped,
        "problem_id": problem_id,
        "engine": engine_name,
        "recipient": recipient,
        "proof_hash": digest,
        "message": engine_result.message,
        "summary": summary,
        "reward": reward,
        "stdout": engine_result.stdout,
        "stderr": engine_result.stderr,
    }


def print_report(result: dict) -> None:
    print(result["status"])
    print(f"problem_id: {result['problem_id']}")
    print(f"engine: {result['engine']}")
    if result.get("proof_hash"):
        # SHA-256 proof_hash for the current issuance ledger. Use payout/work_id.py
        # when a keccak256 work_id is required for certificate or voucher binding.
        print(f"proof_hash: {result['proof_hash']}")
    if result.get("recipient"):
        print(f"recipient: {result['recipient']}")
    print(f"summary: {result['summary']}")
    if result.get("message") and result["message"] not in {result["status"], result["summary"]}:
        print(f"detail: {result['message']}")


def iter_example_dirs(kind: str | None = None) -> list[Path]:
    examples = ROOT / "submissions" / "examples"
    found: list[Path] = []
    for problem_dir in sorted(p for p in examples.iterdir() if p.is_dir()):
        for child in sorted(p for p in problem_dir.iterdir() if p.is_dir()):
            if kind and child.name != kind:
                continue
            found.append(child)
    return found


def iter_live_submissions() -> list[Path]:
    root = ROOT / "submissions"
    skip = {"examples", "TEMPLATE"}
    found: list[Path] = []
    if not root.is_dir():
        return found
    for problem_dir in sorted(p for p in root.iterdir() if p.is_dir() and p.name not in skip):
        if (problem_dir / "submission.json").is_file():
            found.append(problem_dir)
            continue
        for child in sorted(p for p in problem_dir.iterdir() if p.is_dir()):
            if (child / "submission.json").is_file():
                found.append(child)
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify catalog submissions")
    parser.add_argument("--submission", type=Path, help="Path to one submission directory")
    parser.add_argument("--all-examples", action="store_true", help="Run every example submission")
    parser.add_argument("--scan-submissions", action="store_true", help="Verify live submissions/ entries")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    args = parser.parse_args(argv)

    targets: list[Path] = []
    expect_fail: set[Path] = set()
    if args.submission:
        targets.append(args.submission)
    if args.all_examples:
        for path in iter_example_dirs():
            targets.append(path)
            if path.name == "fail":
                expect_fail.add(path.resolve())
    if args.scan_submissions:
        targets.extend(iter_live_submissions())

    if not targets:
        parser.error("provide --submission, --all-examples, or --scan-submissions")

    reports = []
    exit_code = 0
    for target in targets:
        try:
            result = verify_submission(target)
        except Exception as exc:
            result = {
                "ok": False,
                "status": "FAIL",
                "problem_id": target.name,
                "engine": "unknown",
                "summary": "FAIL",
                "message": str(exc),
            }
        reports.append(result)
        if not args.json:
            print(f"== {target} ==")
            print_report(result)
            print()

        resolved = target.resolve()
        if resolved in expect_fail:
            if result.get("ok"):
                exit_code = 1
        elif result.get("skipped"):
            # Missing optional toolchains should not fail the default example sweep.
            if not args.all_examples:
                exit_code = max(exit_code, 2)
        elif not result.get("ok"):
            exit_code = 1

    if args.json:
        print(json.dumps(reports if len(reports) != 1 else reports[0], indent=2, ensure_ascii=False))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
