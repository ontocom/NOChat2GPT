"""Formal-proof adapters. Missing toolchains skip unless CI enables them."""

from __future__ import annotations

import os
import re
from pathlib import Path

from .common import EngineResult, find_entry, require_tool, run_command

LEAN_AXIOM_WHITELIST = {
    "propext",
    "Quot.sound",
    "Classical.choice",
    "Lean.trustCompiler",
}


def _timeout(spec: dict) -> int:
    value = spec.get("timeout_seconds", 60)
    return int(value) if isinstance(value, int) or str(value).isdigit() else 60


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def verify_lean(problem_dir: Path, submission_dir: Path, spec: dict) -> EngineResult:
    missing = require_tool(
        "lean",
        "Install Lean 4 with elan (https://lean-lang.org).",
        "ENABLE_LEAN",
    )
    if missing:
        return missing

    entry = find_entry(problem_dir, submission_dir, spec, (".lean",))
    if entry is None:
        return EngineResult(False, "FAIL", "no .lean file found")

    source = _read(entry)
    if re.search(r"\b(sorry|admit)\b", source):
        return EngineResult(False, "FAIL", "Lean submission contains sorry or admit")

    required = spec.get("required_snippet")
    if isinstance(required, str) and required not in source:
        return EngineResult(False, "FAIL", f"Lean submission is missing required snippet: {required}")

    axioms = spec.get("axiom_whitelist") or sorted(LEAN_AXIOM_WHITELIST)
    allowed = set(axioms)
    declared = set(re.findall(r"^\s*axiom\s+([A-Za-z0-9_'.]+)", source, flags=re.MULTILINE))
    unexpected = sorted(declared - allowed)
    if unexpected:
        return EngineResult(False, "FAIL", f"Lean axioms outside whitelist: {', '.join(unexpected)}")

    try:
        completed = run_command(["lean", str(entry)], cwd=entry.parent, timeout=_timeout(spec))
    except Exception as exc:
        return EngineResult(False, "FAIL", f"lean failed: {exc}")

    if completed.returncode != 0:
        return EngineResult(False, "FAIL", completed.stderr.strip() or "lean rejected the file", completed.stdout, completed.stderr)
    return EngineResult(True, "PASS", "lean checker passed", completed.stdout, completed.stderr)


def verify_rocq(problem_dir: Path, submission_dir: Path, spec: dict) -> EngineResult:
    command = "coqc" if shutil_which("coqc") else "rocq"
    missing = require_tool(
        command if command == "coqc" else "rocq",
        "Install Rocq/Coq so that `coqc` or `rocq` is on PATH.",
        "ENABLE_ROCQ",
    )
    if missing and not shutil_which("coqc") and not shutil_which("rocq"):
        return missing

    entry = find_entry(problem_dir, submission_dir, spec, (".v",))
    if entry is None:
        return EngineResult(False, "FAIL", "no .v file found")
    if re.search(r"\b(Admitted|admit)\b", _read(entry)):
        return EngineResult(False, "FAIL", "Rocq/Coq submission contains Admitted or admit")

    tool = "coqc" if shutil_which("coqc") else "rocq"
    args = [tool, str(entry)] if tool == "coqc" else [tool, "compile", str(entry)]
    try:
        completed = run_command(args, cwd=entry.parent, timeout=_timeout(spec))
    except Exception as exc:
        return EngineResult(False, "FAIL", f"{tool} failed: {exc}")
    if completed.returncode != 0:
        return EngineResult(False, "FAIL", completed.stderr.strip() or f"{tool} rejected the file", completed.stdout, completed.stderr)
    return EngineResult(True, "PASS", "rocq checker passed", completed.stdout, completed.stderr)


def shutil_which(command: str) -> str | None:
    from .common import which

    return which(command)


def verify_isabelle(problem_dir: Path, submission_dir: Path, spec: dict) -> EngineResult:
    missing = require_tool(
        "isabelle",
        "Install Isabelle/HOL so that `isabelle` is on PATH.",
        "ENABLE_ISABELLE",
    )
    if missing:
        return missing
    entry = find_entry(problem_dir, submission_dir, spec, (".thy",))
    if entry is None:
        return EngineResult(False, "FAIL", "no .thy file found")
    if re.search(r"\b(sorry|oops)\b", _read(entry)):
        return EngineResult(False, "FAIL", "Isabelle submission contains sorry or oops")
    try:
        completed = run_command(
            ["isabelle", "process", "-T", str(entry)],
            cwd=entry.parent,
            timeout=_timeout(spec),
        )
    except Exception as exc:
        return EngineResult(False, "FAIL", f"isabelle failed: {exc}")
    if completed.returncode != 0:
        return EngineResult(False, "FAIL", completed.stderr.strip() or "isabelle rejected the file", completed.stdout, completed.stderr)
    return EngineResult(True, "PASS", "isabelle checker passed", completed.stdout, completed.stderr)


def verify_metamath(problem_dir: Path, submission_dir: Path, spec: dict) -> EngineResult:
    command = "metamath" if shutil_which("metamath") else "mmverify.py"
    missing = require_tool(
        command,
        "Install Metamath (`metamath`) or put `mmverify.py` on PATH.",
        "ENABLE_METAMATH",
    )
    if missing:
        return missing
    entry = find_entry(problem_dir, submission_dir, spec, (".mm",))
    if entry is None:
        return EngineResult(False, "FAIL", "no .mm file found")
    args = [command, str(entry)] if command != "metamath" else ["metamath", f"read {entry}", "verify proof *", "exit"]
    try:
        completed = run_command(args, cwd=entry.parent, timeout=_timeout(spec))
    except Exception as exc:
        return EngineResult(False, "FAIL", f"metamath failed: {exc}")
    if completed.returncode != 0:
        return EngineResult(False, "FAIL", completed.stderr.strip() or "metamath rejected the file", completed.stdout, completed.stderr)
    return EngineResult(True, "PASS", "metamath checker passed", completed.stdout, completed.stderr)


def verify_hollight(problem_dir: Path, submission_dir: Path, spec: dict) -> EngineResult:
    missing = require_tool(
        "ocaml",
        "Install HOL Light and OCaml so that `ocaml` is on PATH.",
        "ENABLE_HOLLIGHT",
    )
    if missing:
        return missing
    entry = find_entry(problem_dir, submission_dir, spec, (".ml",))
    if entry is None:
        return EngineResult(False, "FAIL", "no .ml file found")
    hol_dir = os.environ.get("HOLLIGHT_DIR")
    if not hol_dir:
        return EngineResult(
            False,
            "SKIP",
            "SKIP: HOLLIGHT_DIR is not set. Point it at a HOL Light checkout, or set ENABLE_HOLLIGHT=1 in CI after installing.",
            skipped=True,
        )
    try:
        completed = run_command(["ocaml", "-I", hol_dir, str(entry)], cwd=entry.parent, timeout=_timeout(spec))
    except Exception as exc:
        return EngineResult(False, "FAIL", f"HOL Light failed: {exc}")
    if completed.returncode != 0:
        return EngineResult(False, "FAIL", completed.stderr.strip() or "HOL Light rejected the file", completed.stdout, completed.stderr)
    return EngineResult(True, "PASS", "hol light checker passed", completed.stdout, completed.stderr)


def verify_agda(problem_dir: Path, submission_dir: Path, spec: dict) -> EngineResult:
    missing = require_tool(
        "agda",
        "Install Agda so that `agda` is on PATH.",
        "ENABLE_AGDA",
    )
    if missing:
        return missing
    entry = find_entry(problem_dir, submission_dir, spec, (".agda",))
    if entry is None:
        return EngineResult(False, "FAIL", "no .agda file found")
    source = _read(entry)
    if re.search(r"\b(postulate|sorry)\b", source) and not spec.get("allow_postulates"):
        return EngineResult(False, "FAIL", "Agda submission contains postulate or sorry")
    try:
        completed = run_command(["agda", "--safe", str(entry)], cwd=entry.parent, timeout=_timeout(spec))
    except Exception as exc:
        return EngineResult(False, "FAIL", f"agda failed: {exc}")
    if completed.returncode != 0:
        return EngineResult(False, "FAIL", completed.stderr.strip() or "agda rejected the file", completed.stdout, completed.stderr)
    return EngineResult(True, "PASS", "agda checker passed", completed.stdout, completed.stderr)
