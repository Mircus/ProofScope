"""Very limited Lean source scanner used for bootstrapping examples.

NOT a Lean elaborator, proof extractor, dependency oracle, or verifier.
It handles single-line theorem declarations and common single-line tactics.
"""
from __future__ import annotations

from pathlib import Path
import re

from .schema import parse_trace, Trace

DECL = re.compile(r"^\s*(?:private\s+|protected\s+)?(theorem|lemma)\s+([A-Za-z_][\w'.]*)\b(.*):=\s*by\s*(?:--.*)?$")
TACTIC = re.compile(r"^(exact|apply|refine|rw|simp|simpa|intro|intros|obtain|have|constructor|induction|cases|rcases|use|omega|aesop|rfl|calc|linarith|nlinarith|ring|norm_num)\b")
TOPLEVEL = re.compile(r"^(?:theorem|lemma|def|example|namespace|section|end|open|variable|instance|class|structure|inductive)\b")


def scan_lean(source: str | Path, theorem: str) -> Trace:
    path = Path(source).resolve()
    lines = path.read_text(encoding="utf-8").splitlines()
    start = -1
    declaration = ""
    for i, line in enumerate(lines):
        m = DECL.match(line)
        if m and m.group(2) == theorem:
            start = i
            declaration = line.strip()
            break
    if start < 0:
        raise ValueError(f"No single-line 'theorem/lemma {theorem} ... := by' declaration found")
    steps = []
    previous = None
    for index in range(start + 1, len(lines)):
        raw = lines[index]
        if TOPLEVEL.match(raw):
            break
        stripped = raw.strip()
        if not stripped or stripped.startswith("--"):
            continue
        parsed = TACTIC.match(stripped)
        if not parsed:
            continue
        tactic = parsed.group(1)
        sid = f"s{len(steps) + 1}"
        tags = []
        if tactic in {"refine", "use", "obtain"}:
            tags = ["construction"]
        if tactic == "induction":
            tags = ["induction"]
        role = "conclusion" if tactic in {"exact", "simpa", "rfl", "omega", "aesop"} else "support"
        steps.append({
            "id": sid, "label": tactic,
            "statement": stripped, "kind": "tactic", "role": role,
            "tags": tags, "depends_on": [previous] if previous else [],
            "evidence": {"file": path.name, "line_start": index + 1, "line_end": index + 1},
        })
        previous = sid
    if not steps:
        raise ValueError(f"No supported tactic lines found in theorem {theorem}")
    payload = {
        "schema_version": 1, "theorem_id": theorem, "title": theorem.replace("_", " "),
        "statement": declaration, "assumptions": [], "lean_file": path.name,
        "provenance": "heuristic-source-scan", "steps": steps,
    }
    return parse_trace(payload, path)
