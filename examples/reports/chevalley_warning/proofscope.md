# ProofScope — Chevalley–Warning: degree, counting and cancellation

**Statement:** Over a finite field F_q of characteristic p, if the sum of the degrees of r polynomials in n variables is less than n, the number of common zeros is divisible by p.

**Proof trace provenance:** `curated`  
**Lean status:** `NOT_CHECKED`  
**Verification scope:** No Lean checker was run.

## Suggested conceptual mechanisms (NOT verified)

### Cancellation / annihilation

An algebraic or summation operation eliminates terms.

Evidence step IDs: `s4, s5, s6, s7`. Basis: curated tags. Status: `INTERPRETIVE`.

### Counting by algebraic encoding

A counting statement is encoded as an algebraic expression.

Evidence step IDs: `s1, s2, s8, s3`. Basis: curated tags + lexical hints. Status: `INTERPRETIVE`.

### Degree / dimension obstruction

A degree or dimension bound rules out a configuration.

Evidence step IDs: `s3, s6, s7`. Basis: curated tags + lexical hints. Status: `INTERPRETIVE`.

### Reduction / change of representation

A difficult goal is transferred to another representation or equivalent problem.

Evidence step IDs: `s2, s5`. Basis: curated tags. Status: `INTERPRETIVE`.

### Witness / object construction

An object is constructed to meet the target property.

Evidence step IDs: `s1`. Basis: curated tags. Status: `INTERPRETIVE`.

## Explanatory backbone (heuristic, NOT a formal proof)

- **s1: Finite-field zero indicator** — Define P(x) = product_i (1 - f_i(x)^(q-1)); P(x)=1 on common zeros and 0 otherwise.
- **s2: Encode the common-zero count** — Sum of P over F_q^n equals N viewed as an element of F_q.
- **s3: Degree of the indicator polynomial** — deg(P) <= (q-1) sum_i deg(f_i) < n(q-1).
- **s4: Finite-field power sums** — Sum_{a in F_q} a^m = 0 unless m is a positive multiple of (q-1), in which case it equals -1 in F_q; for m=0 the sum is q=0 in F_q.
- **s6: Degree obstruction** — A monomial can have nonzero global sum only if every exponent is at least q-1; therefore its total degree is at least n(q-1).
- **s7: Global annihilation** — By linearity and the degree bound, every monomial in P has vanishing sum; hence the global sum of P is zero.
- **s8: Characteristic forces divisibility** — The element of F_q corresponding to N is zero, hence p divides N.

## Counterfactual research questions

- **Which of the listed assumptions can be weakened without invalidating the theorem?**
  - Suggested approach: Seek a new proof or a genuine countermodel; failure of an existing proof is not evidence of necessity.
- **Does the conceptual backbone transfer to a structurally different example?**
  - Suggested approach: Extract a shared intermediate lemma, then try formal reconstruction in the new setting.
- **What changes in the infinite-dimensional or infinite setting?**
  - Suggested approach: Test canonical infinite counterexamples, then identify missing compactness/finiteness conditions.
- **Does the argument survive over rings, or under changes of characteristic?**
  - Suggested approach: Isolate inverse-using steps; test finite rings and build counterexamples.
- **Is the degree/dimension inequality sharp?**
  - Suggested approach: Test boundary cases and seek explicit counterexamples at the threshold.

## Complete annotated trace

- `s1` **Finite-field zero indicator** (depends: none; role: key): Define P(x) = product_i (1 - f_i(x)^(q-1)); P(x)=1 on common zeros and 0 otherwise. — no source-range claim
- `s2` **Encode the common-zero count** (depends: s1; role: key): Sum of P over F_q^n equals N viewed as an element of F_q. — no source-range claim
- `s3` **Degree of the indicator polynomial** (depends: s1; role: support): deg(P) <= (q-1) sum_i deg(f_i) < n(q-1). — no source-range claim
- `s4` **Finite-field power sums** (depends: none; role: key): Sum_{a in F_q} a^m = 0 unless m is a positive multiple of (q-1), in which case it equals -1 in F_q; for m=0 the sum is q=0 in F_q. — no source-range claim
- `s5` **Factor monomial sums** (depends: s4; role: support): A sum of a multivariate monomial across F_q^n factors as a product of one-variable power sums. — no source-range claim
- `s6` **Degree obstruction** (depends: s3, s5; role: key): A monomial can have nonzero global sum only if every exponent is at least q-1; therefore its total degree is at least n(q-1). — no source-range claim
- `s7` **Global annihilation** (depends: s3, s5, s6; role: key): By linearity and the degree bound, every monomial in P has vanishing sum; hence the global sum of P is zero. — no source-range claim
- `s8` **Characteristic forces divisibility** (depends: s2, s7; role: conclusion): The element of F_q corresponding to N is zero, hence p divides N. — no source-range claim

## Trust boundaries

- Source trace structure and links have not been kernel-certified by ProofScope.
- A Lean file check, if present, checks that source file; it does not certify this conceptual graph.
- All discovered concepts are interpretations, never proven equivalences or minimal hypotheses.
- Concept scores are uncalibrated ranking heuristics, not probabilities of mathematical correctness.
- Open questions are proposals, not theorems or verified counterexamples.
