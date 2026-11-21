"""Conservative concept discovery, graph selection, and counterfactual prompts.

Never upgrades a semantic reading to formally certified status.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import re
from typing import Any

from .schema import Trace, Step


@dataclass(frozen=True)
class ConceptRule:
    tag: str
    label: str
    explanation: str
    hints: tuple[str, ...]


RULES = (
    ConceptRule("construction", "Witness / object construction",
        "An object is constructed to meet the target property.",
        (r"\brefine\b", r"\bexists\b", r"\bconstruct\b", r"\bchoose\b", r"\bwitness\b")),
    ConceptRule("invariant", "Invariant / conservation",
        "A property is proposed to persist under the relevant operations.",
        (r"\binvariant\b", r"\bpreserv(?:e|ed|ation)\b", r"\bconserv(?:e|ation)\b")),
    ConceptRule("reduction", "Reduction / change of representation",
        "A difficult goal is transferred to another representation or equivalent problem.",
        (r"\breduc(?:e|tion)\b", r"\bequivalen(?:t|ce)\b", r"\btransform\b")),
    ConceptRule("counting", "Counting by algebraic encoding",
        "A counting statement is encoded as an algebraic expression.",
        (r"\bcount(?:ing)?\b", r"\bindicator\b", r"\bnumber of zeros\b")),
    ConceptRule("cancellation", "Cancellation / annihilation",
        "An algebraic or summation operation eliminates terms.",
        (r"\bcancell?ation\b", r"\bvanish(?:es|ing)?\b", r"\bannihilat", r"\bpower sums?\b")),
    ConceptRule("degree", "Degree / dimension obstruction",
        "A degree or dimension bound rules out a configuration.",
        (r"\bdegree\b", r"\bdimension\b", r"\brank\b", r"\bobstruction\b")),
    ConceptRule("symmetry", "Symmetry / equivariance",
        "A symmetry reduces the effective problem or constrains the answer.",
        (r"\bsymmetr", r"\bequivarian", r"\bgroup action\b")),
    ConceptRule("compactness", "Compactness / local-to-global",
        "Local or finite information is proposed to yield a global conclusion.",
        (r"\bcompactness\b", r"\blocal.to.global\b")),
    ConceptRule("induction", "Inductive structure",
        "A conclusion follows through a base case and a recursive step.",
        (r"\binduction\b", r"\binductive\b")),
    ConceptRule("duality", "Duality",
        "An argument passes to a dual object or complementary description.",
        (r"\bdual(?:ity)?\b", r"\badjoint\b")),
)


def _depths(trace: Trace) -> dict[str, int]:
    by_id = {s.id: s for s in trace.steps}
    depths: dict[str, int] = {}
    def get(sid: str) -> int:
        if sid not in depths:
            deps = by_id[sid].depends_on
            depths[sid] = 0 if not deps else 1 + max(get(d) for d in deps)
        return depths[sid]
    for step in trace.steps:
        get(step.id)
    return depths


def _concepts(trace: Trace) -> list[dict[str, Any]]:
    concepts = []
    for rule in RULES:
        curated = [s.id for s in trace.steps if rule.tag in s.tags]
        lexical = [s.id for s in trace.steps if s.id not in curated and any(
            re.search(pattern, s.statement + " " + s.label, re.I) for pattern in rule.hints)]
        if not curated and not lexical:
            continue
        concepts.append({
            "id": rule.tag,
            "label": rule.label,
            "description": rule.explanation,
            "step_ids": curated + lexical,
            "basis": "curated tags + lexical hints" if curated and lexical else
                     ("curated tags" if curated else "lexical hints"),
            "status": "INTERPRETIVE",
            "score": round(min(0.90, (0.76 if curated else 0.27) + 0.035 * (len(curated) + len(lexical))), 2),
        })
    return sorted(concepts, key=lambda c: (-c["score"], c["label"]))


def _backbone(trace: Trace) -> list[str]:
    """A heuristic ranking of significant steps, NOT a minimal formal proof."""
    usage = defaultdict(int)
    for s in trace.steps:
        for dep in s.depends_on:
            usage[dep] += 1
    priority = {"key": 5, "conclusion": 5, "support": 1, "administrative": -3}
    scored = sorted(enumerate(trace.steps),
        key=lambda pair: (-(priority[pair[1].role] + min(usage[pair[1].id], 3)), pair[0]))
    selected = {s.id for _, s in scored[:min(7, len(scored))]}
    return [s.id for s in trace.steps if s.id in selected]


def _questions(trace: Trace, concepts: list[dict[str, Any]]) -> list[dict[str, str]]:
    text = " ".join([trace.statement, *trace.assumptions]).lower()
    questions = [
        {"question": "Which of the listed assumptions can be weakened without invalidating the theorem?",
         "method": "Seek a new proof or a genuine countermodel; failure of an existing proof is not evidence of necessity."},
        {"question": "Does the conceptual backbone transfer to a structurally different example?",
         "method": "Extract a shared intermediate lemma, then try formal reconstruction in the new setting."},
    ]
    if "finite" in text or "dimension" in text:
        questions.append({"question": "What changes in the infinite-dimensional or infinite setting?",
                          "method": "Test canonical infinite counterexamples, then identify missing compactness/finiteness conditions."})
    if "commut" in text:
        questions.append({"question": "Is commutativity essential, or would a weaker identity suffice?",
                          "method": "Search small noncommutative structures and try proving a weakened variant."})
    if "field" in text or "f_q" in text or "characteristic" in text:
        questions.append({"question": "Does the argument survive over rings, or under changes of characteristic?",
                          "method": "Isolate inverse-using steps; test finite rings and build counterexamples."})
    if any(c["id"] == "degree" for c in concepts):
        questions.append({"question": "Is the degree/dimension inequality sharp?",
                          "method": "Test boundary cases and seek explicit counterexamples at the threshold."})
    return [{**q, "status": "OPEN_QUESTION"} for q in questions]


def analyze_trace(trace: Trace, verification: dict[str, Any] | None = None) -> dict[str, Any]:
    concepts = _concepts(trace)
    depths = _depths(trace)
    steps = []
    for step in trace.steps:
        record = step.as_dict()
        record["depth"] = depths[step.id]
        record["interpretation_status"] = "INTERPRETIVE"
        steps.append(record)
    return {
        "schema_version": 1,
        "engine_version": "0.1.0",
        "theorem_id": trace.theorem_id,
        "title": trace.title,
        "statement": trace.statement,
        "assumptions": list(trace.assumptions),
        "provenance": trace.provenance,
        "lean_file": trace.lean_file,
        "verification": verification or {"status": "NOT_CHECKED", "scope": "No Lean checker was run."},
        "steps": steps,
        "concepts": concepts,
        "backbone_step_ids": _backbone(trace),
        "backbone_status": "HEURISTIC_SELECTION",
        "questions": _questions(trace, concepts),
        "trust_notes": [
            "Source trace structure and links have not been kernel-certified by ProofScope.",
            "A Lean file check, if present, checks that source file; it does not certify this conceptual graph.",
            "All discovered concepts are interpretations, never proven equivalences or minimal hypotheses.",
            "Concept scores are uncalibrated ranking heuristics, not probabilities of mathematical correctness.",
            "Open questions are proposals, not theorems or verified counterexamples.",
        ],
    }
