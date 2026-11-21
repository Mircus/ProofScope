# Architecture and data model

## The essential separation

`ProofScope` combines a heuristic interpreter and a separate, optional Lean source validator. These are deliberately *not* treated as interchangeable.

- **Trace validation** is structural: JSON schema version, unique node IDs, valid edges, acyclicity, source spans.
- **Lean validation** is computational: the installed Lean binary accepts or rejects an entire specified source file. Files with a textual `sorry` or `admit` token are conservatively rejected before running Lean. An imported axiom or custom axiom remains outside this conservative check's guarantees.
- **Concept inference** is interpretive: tags, patterns, key-step ranking, hypothesis questions. It never becomes formally true merely because Lean accepts a file.

## JSON trace v1

```json
{
  "schema_version": 1,
  "theorem_id": "MyTheorem",
  "title": "Descriptive title",
  "statement": "Human-rendered theorem statement",
  "assumptions": ["A1"],
  "provenance": "curated",
  "lean_file": "../lean/MyTheorem.lean",
  "steps": [
    {
      "id": "s1",
      "label": "Construct an invariant",
      "statement": "Plain-language description of the move",
      "kind": "construction",
      "depends_on": [],
      "tags": ["invariant", "construction"],
      "role": "key",
      "evidence": {"file": "MyTheorem.lean", "line_start": 10, "line_end": 12}
    }
  ]
}
```

Supported provenance tags: `curated`, `heuristic-source-scan`, `external-trace`. These are not security attestations. Supported roles: `administrative`, `support`, `key`, `conclusion`. Tags are descriptive and currently unchecked. Evidence spans are location pointers supplied by the input and are not automatically verified against the file.

## Backbone, not minimal proof

The heuristic backbone ranks nodes using manually provided roles and observed graph reuse. It makes no claim to find the shortest path or the logically minimal premise set. Proof-theoretic minimization is a separate and difficult research problem.

## Next engineering milestone: actual Lean dependency extraction

A robust Lean bridge should:

1. Read fully elaborated `Lean.Expr` values from the environment and their types, with version-locked Lean APIs.
2. Record references to constants via used-constant analysis and maintain a typed dependency graph; distinguish theorem, definition, axiom, instance and generated helper constants.
3. Optionally capture tactic-state transitions using Lean elaboration info / LeanDojo, retaining explicit goal snapshots and source ranges.
4. Associate source spans with elaborated statements and record precise file hashes.
5. Build a stable proof-export protocol with explicit checker version, module, declaration name and trusted axioms.
6. Check exported intermediate lemmas in Lean and store certificate hashes; keep interpretations separately annotated.

`Expr.getUsedConstants` and Lean's elaboration InfoTree infrastructure are natural starting points, but no untested Lean metaprogramming plug-in is represented here as complete.

## Mathematical evaluation

- Human mathematicians rate explanatory fidelity, not only fluency.
- Transfer tasks require applying a discovered mechanism to a new theorem.
- Counterfactual tests must distinguish missing proof methods from genuine countermodels.
- Compare alternative proofs of the same theorem to detect structure beyond common wording.
- Pair every concept claim with provenance and an uncertainty category.
