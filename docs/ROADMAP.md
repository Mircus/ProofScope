# Research development plan

The proof-to-concept problem contains at least three distinct scientific challenges:

1. **Provenance extraction** from elaborated Lean proof objects (engineering, v0.2).
2. **Abstraction discovery** over proof DAGs (research, v0.3–v0.4).
3. **Explanatory transfer** measured on unfamiliar mathematical tasks (evaluation, v0.5+).

## First 10–20 hours

- Complete a version-locked Lean 4 exporter that gets theorem types and dependency constants from `Lean.Expr`. Validate its output against `#print axioms` and manual proof inspection on 10 examples.
- Capture proof-state transitions when available through an elaboration trace provider; do not pretend that constant dependencies reconstruct tactics.
- Create five annotated Mathlib case studies with at least two independent mathematical reviewers each.
- Implement a human-in-the-loop concept annotation editor; save provenance and the annotations as separate files.
- Collect mechanism-transfer problems that cannot be solved by mere lexical matching.

## False shortcuts to avoid

- Treating the number of times a lemma appears as its mathematical significance.
- Treating an LLM explanation as kernel-certified.
- Claiming assumptions are necessary merely because a chosen proof invokes them.
- Assuming a shorter certificate is a better explanation.
- Claiming that a graph with source-position edges equals the underlying proof DAG.
