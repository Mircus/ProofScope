"""Versioned input format and validation for proof traces.

Dependencies represent *claimed/extracted* relationships, not kernel-checked
implications. Formal source checking is a separate step (verify.py).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import json
import re
from typing import Any


class TraceError(ValueError):
    """Unusable or malformed trace."""


@dataclass(frozen=True)
class Evidence:
    file: str
    line_start: int
    line_end: int

    @classmethod
    def parse(cls, data: dict[str, Any] | None) -> Evidence | None:
        if data is None:
            return None
        if not isinstance(data, dict):
            raise TraceError("evidence must be an object")
        filename = data.get("file")
        start = data.get("line_start")
        end = data.get("line_end", start)
        if not isinstance(filename, str) or not filename.strip():
            raise TraceError("evidence.file must be nonempty")
        if (type(start) is not int or type(end) is not int or start < 1 or end < start):
            raise TraceError(f"invalid line range in evidence {filename!r}")
        return cls(filename, start, end)

    def as_dict(self) -> dict[str, Any]:
        return {"file": self.file, "line_start": self.line_start, "line_end": self.line_end}


@dataclass(frozen=True)
class Step:
    id: str
    label: str
    statement: str
    kind: str
    depends_on: tuple[str, ...]
    tags: tuple[str, ...]
    role: str
    evidence: Evidence | None

    def as_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "label": self.label,
            "statement": self.statement,
            "kind": self.kind,
            "depends_on": list(self.depends_on),
            "tags": list(self.tags),
            "role": self.role,
            "evidence": self.evidence.as_dict() if self.evidence else None,
        }


@dataclass(frozen=True)
class Trace:
    theorem_id: str
    title: str
    statement: str
    assumptions: tuple[str, ...]
    steps: tuple[Step, ...]
    provenance: str
    lean_file: str | None
    trace_path: Path

    def as_dict(self) -> dict[str, Any]:
        return {
            "schema_version": 1,
            "theorem_id": self.theorem_id,
            "title": self.title,
            "statement": self.statement,
            "assumptions": list(self.assumptions),
            "provenance": self.provenance,
            "lean_file": self.lean_file,
            "steps": [s.as_dict() for s in self.steps],
        }


def _strings(value: Any, field: str) -> tuple[str, ...]:
    if not isinstance(value, list) or any(not isinstance(x, str) for x in value):
        raise TraceError(f"{field} must be a list of strings")
    return tuple(value)


def parse_trace(payload: Any, location: str | Path = "<memory>") -> Trace:
    if not isinstance(payload, dict):
        raise TraceError("trace must be a JSON object")
    if payload.get("schema_version") != 1:
        raise TraceError("expected schema_version=1")
    for key in ("theorem_id", "title", "statement"):
        if not isinstance(payload.get(key), str) or not payload[key].strip():
            raise TraceError(f"{key} must be a nonempty string")
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_.-]{0,127}", payload["theorem_id"]):
        raise TraceError("theorem_id must be an ASCII identifier")
    provenance = payload.get("provenance", "curated")
    if provenance not in {"curated", "heuristic-source-scan", "external-trace"}:
        raise TraceError("invalid provenance; accepted: curated, heuristic-source-scan, external-trace")
    lean_file = payload.get("lean_file")
    if lean_file is not None and (not isinstance(lean_file, str) or not lean_file.strip()):
        raise TraceError("lean_file must be a nonempty string or null")
    raw_steps = payload.get("steps")
    if not isinstance(raw_steps, list) or not raw_steps or len(raw_steps) > 1000:
        raise TraceError("steps must contain 1 to 1000 entries")
    steps: list[Step] = []
    for i, raw in enumerate(raw_steps):
        if not isinstance(raw, dict):
            raise TraceError(f"steps[{i}] must be an object")
        sid = raw.get("id")
        if not isinstance(sid, str) or not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]{0,63}", sid):
            raise TraceError(f"invalid step id at steps[{i}]")
        label = raw.get("label", sid)
        statement = raw.get("statement", "")
        kind = raw.get("kind", "argument")
        role = raw.get("role", "support")
        if not isinstance(label, str) or not isinstance(statement, str) or not isinstance(kind, str):
            raise TraceError(f"invalid text field in {sid}")
        if role not in {"support", "key", "conclusion", "administrative"}:
            raise TraceError(f"invalid role for {sid}")
        steps.append(Step(
            id=sid, label=label, statement=statement, kind=kind,
            depends_on=_strings(raw.get("depends_on", []), f"{sid}.depends_on"),
            tags=_strings(raw.get("tags", []), f"{sid}.tags"), role=role,
            evidence=Evidence.parse(raw.get("evidence")),
        ))
    ids = [s.id for s in steps]
    if len(ids) != len(set(ids)):
        raise TraceError("duplicate step id")
    known = set(ids)
    for step in steps:
        if step.id in step.depends_on:
            raise TraceError(f"self dependency at {step.id}")
        missing = set(step.depends_on) - known
        if missing:
            raise TraceError(f"unknown dependency {sorted(missing)} at {step.id}")
        if len(set(step.depends_on)) != len(step.depends_on):
            raise TraceError(f"duplicate dependency at {step.id}")
    by_id = {s.id: s for s in steps}
    state: dict[str, int] = {}
    def visit(sid: str) -> None:
        if state.get(sid) == 1:
            raise TraceError(f"cyclic dependency containing {sid}")
        if state.get(sid) == 2:
            return
        state[sid] = 1
        for dep in by_id[sid].depends_on:
            visit(dep)
        state[sid] = 2
    for sid in ids:
        visit(sid)
    return Trace(
        theorem_id=payload["theorem_id"], title=payload["title"], statement=payload["statement"],
        assumptions=_strings(payload.get("assumptions", []), "assumptions"),
        steps=tuple(steps), provenance=provenance, lean_file=lean_file,
        trace_path=Path(location).resolve(),
    )


def read_trace(path: str | Path) -> Trace:
    source = Path(path)
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise TraceError(f"cannot read trace {source}: {exc}") from exc
    return parse_trace(data, source)


def write_trace(trace: Trace, path: str | Path) -> None:
    dest = Path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(trace.as_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
