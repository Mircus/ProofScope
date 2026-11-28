# ProofScope — Commutativity under reassociation

**Statement:** For natural numbers a,b,c: a + (b + c) = b + (a + c)

**Proof trace provenance:** `curated`  
**Lean status:** `NOT_CHECKED`  
**Verification scope:** No Lean checker was run.

## Suggested conceptual mechanisms (NOT verified)

### Reduction / change of representation

A difficult goal is transferred to another representation or equivalent problem.

Evidence step IDs: `s1, s3`. Basis: curated tags. Status: `INTERPRETIVE`.

### Symmetry / equivariance

A symmetry reduces the effective problem or constrains the answer.

Evidence step IDs: `s2`. Basis: curated tags. Status: `INTERPRETIVE`.

## Explanatory backbone (heuristic, NOT a formal proof)

- **s1: Expose the adjacent pair** — Apply associativity backwards to replace a+(b+c) with (a+b)+c.
- **s2: Swap by commutativity** — Replace a+b by b+a without changing the final addend c.
- **s3: Restore grouping** — Use associativity to obtain b+(a+c).

## Counterfactual research questions

- **Which of the listed assumptions can be weakened without invalidating the theorem?**
  - Suggested approach: Seek a new proof or a genuine countermodel; failure of an existing proof is not evidence of necessity.
- **Does the conceptual backbone transfer to a structurally different example?**
  - Suggested approach: Extract a shared intermediate lemma, then try formal reconstruction in the new setting.

## Complete annotated trace

- `s1` **Expose the adjacent pair** (depends: none; role: key): Apply associativity backwards to replace a+(b+c) with (a+b)+c. — `examples/lean/RotateAdd.lean:7`
- `s2` **Swap by commutativity** (depends: s1; role: key): Replace a+b by b+a without changing the final addend c. — `examples/lean/RotateAdd.lean:8`
- `s3` **Restore grouping** (depends: s2; role: conclusion): Use associativity to obtain b+(a+c). — `examples/lean/RotateAdd.lean:9`

## Trust boundaries

- Source trace structure and links have not been kernel-certified by ProofScope.
- A Lean file check, if present, checks that source file; it does not certify this conceptual graph.
- All discovered concepts are interpretations, never proven equivalences or minimal hypotheses.
- Concept scores are uncalibrated ranking heuristics, not probabilities of mathematical correctness.
- Open questions are proposals, not theorems or verified counterexamples.
