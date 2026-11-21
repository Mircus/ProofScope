"""Run an installed Lean checker with a fixed executable/argument shape.

Crucial scope limit: file acceptance does not certify ProofScope's graph or
prove equivalence of the human-readable prose to the formal declaration.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
import re
import shutil
import subprocess
from typing import Any


# Conservative guard. Matches in comments/strings cause false positives by design;
# users can explicitly inspect them. Lean's own warnings are not silently trusted.
HOLES = re.compile(r"\b(sorry|admit)\b")


def verify_file(path: str | Path, tool: str = "lake", timeout: int = 90) -> dict[str, Any]:
    source = Path(path).resolve()
    if not source.exists() or not source.is_file():
        return {"status": "UNAVAILABLE", "scope": "Lean source file not found", "file": str(source)}
    if source.suffix.lower() != ".lean":
        return {"status": "UNAVAILABLE", "scope": "Can only check .lean source", "file": str(source)}
    if tool not in {"lean", "lake"}:
        raise ValueError("tool must be 'lean' or 'lake'")
    source_text = source.read_text(encoding="utf-8")
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    base: dict[str, Any] = {
        "file": str(source), "sha256": digest,
        "scope": "Typecheck of complete Lean source file only; no certified mapping to concepts or trace edges",
        "checker": tool,
    }
    if HOLES.search(source_text):
        return {**base, "status": "UNTRUSTED_HOLES", "detail": "Token 'sorry' or 'admit' detected; conservative precheck blocked verification"}
    if shutil.which(tool) is None:
        return {**base, "status": "UNAVAILABLE", "detail": f"{tool} executable was not found on PATH"}
    command = [tool, "env", "lean", str(source)] if tool == "lake" else [tool, str(source)]
    try:
        proc = subprocess.run(command, cwd=str(source.parent), capture_output=True,
                              text=True, encoding="utf-8", errors="replace", timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {**base, "status": "UNAVAILABLE", "detail": f"checker could not finish: {exc}"}
    status = "FILE_ACCEPTED_BY_LEAN" if proc.returncode == 0 else "FAILED"
    return {**base, "status": status, "exit_code": proc.returncode,
            "detail": (proc.stdout + "\n" + proc.stderr).strip()[:3000], "command": command}
