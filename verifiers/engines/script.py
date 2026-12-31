"""Built-in engines for Python, JSON, CSV, and TXT submissions."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

from .common import EngineResult, run_command


def _timeout(spec: dict) -> int:
    value = spec.get("timeout_seconds", 30)
    return int(value) if isinstance(value, int) or str(value).isdigit() else 30


def verify_python(problem_dir: Path, submission_dir: Path, spec: dict) -> EngineResult:
    entry = spec.get("entry", "verify.py")
    script = problem_dir / entry
    if not script.is_file():
        return EngineResult(False, "FAIL", f"missing checker {entry}")

    try:
        completed = run_command(
            [sys.executable, str(script), str(submission_dir)],
            cwd=problem_dir,
            timeout=_timeout(spec),
        )
    except Exception as exc:  # timeout or OS error
        return EngineResult(False, "FAIL", f"python checker failed: {exc}")

    stdout = completed.stdout.strip()
    stderr = completed.stderr.strip()
    passed = completed.returncode == 0 and "PASS" in stdout.splitlines()[:1] + stdout.split()
    if completed.returncode == 0 and stdout.splitlines() and stdout.splitlines()[0].strip() == "PASS":
        passed = True
    if passed:
        return EngineResult(True, "PASS", "python checker passed", stdout, stderr)
    detail = stdout or stderr or f"exit {completed.returncode}"
    return EngineResult(False, "FAIL", detail, stdout, stderr)


def verify_json(problem_dir: Path, submission_dir: Path, spec: dict) -> EngineResult:
    required = spec.get("submission", {}).get("required_files") or ["answer.json"]
    expected_path = problem_dir / spec.get("answer_key", "answer.json")
    expected = None
    if expected_path.is_file():
        expected = json.loads(expected_path.read_text(encoding="utf-8"))

    for name in required:
        path = submission_dir / name
        if not path.is_file():
            return EngineResult(False, "FAIL", f"missing {name}")
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return EngineResult(False, "FAIL", f"{name} is not valid JSON")
        if expected is not None and name == required[0] and payload != expected:
            return EngineResult(False, "FAIL", f"{name} does not match the standard answer")
    return EngineResult(True, "PASS", "json checker passed", "PASS")


def verify_csv(problem_dir: Path, submission_dir: Path, spec: dict) -> EngineResult:
    required = spec.get("submission", {}).get("required_files") or ["answer.csv"]
    expected_path = problem_dir / spec.get("answer_key", "answer.csv")
    expected_rows = None
    if expected_path.is_file():
        with expected_path.open(encoding="utf-8", newline="") as handle:
            expected_rows = list(csv.reader(handle))

    for name in required:
        path = submission_dir / name
        if not path.is_file():
            return EngineResult(False, "FAIL", f"missing {name}")
        with path.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.reader(handle))
        if not rows:
            return EngineResult(False, "FAIL", f"{name} is empty")
        if expected_rows is not None and rows != expected_rows:
            return EngineResult(False, "FAIL", f"{name} does not match the standard answer")
    return EngineResult(True, "PASS", "csv checker passed", "PASS")


def verify_txt(problem_dir: Path, submission_dir: Path, spec: dict) -> EngineResult:
    required = spec.get("submission", {}).get("required_files") or ["answer.txt"]
    expected_path = problem_dir / spec.get("answer_key", "answer.txt")
    expected = expected_path.read_text(encoding="utf-8").strip() if expected_path.is_file() else None

    for name in required:
        path = submission_dir / name
        if not path.is_file():
            return EngineResult(False, "FAIL", f"missing {name}")
        text = path.read_text(encoding="utf-8").strip()
        if not text:
            return EngineResult(False, "FAIL", f"{name} is empty")
        if expected is not None and text != expected:
            return EngineResult(False, "FAIL", f"{name} does not match the standard answer")
    return EngineResult(True, "PASS", "txt checker passed", "PASS")
