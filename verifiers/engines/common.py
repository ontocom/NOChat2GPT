"""Shared helpers for verification engines."""

from __future__ import annotations

import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence


SKIP_EXIT = 2


@dataclass
class EngineResult:
    ok: bool
    status: str
    message: str
    stdout: str = ""
    stderr: str = ""
    skipped: bool = False


def which(command: str) -> str | None:
    return shutil.which(command)


def require_tool(command: str, install_hint: str, enable_flag: str) -> EngineResult | None:
    if which(command):
        return None
    enabled = os.environ.get(enable_flag, "").strip() in {"1", "true", "TRUE", "yes"}
    message = (
        f"SKIP: `{command}` is not installed. {install_hint} "
        f"Set {enable_flag}=1 in CI after installing the toolchain."
    )
    if enabled:
        return EngineResult(ok=False, status="FAIL", message=message.replace("SKIP:", "FAIL:"))
    return EngineResult(ok=False, status="SKIP", message=message, skipped=True)


def run_command(
    args: Sequence[str],
    cwd: Path,
    timeout: int,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        list(args),
        cwd=str(cwd),
        timeout=timeout,
        check=False,
        capture_output=True,
        text=True,
    )


def find_entry(problem_dir: Path, submission_dir: Path, spec: dict, suffixes: tuple[str, ...]) -> Path | None:
    entry = spec.get("entry")
    candidates: list[Path] = []
    if entry:
        candidates.extend([submission_dir / entry, problem_dir / entry])
    for folder in (submission_dir, problem_dir):
        for suffix in suffixes:
            candidates.extend(sorted(folder.glob(f"*{suffix}")))
    for path in candidates:
        if path.is_file():
            return path
    return None
