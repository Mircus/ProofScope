# Trust model: what ProofScope has and has not established

| Surface | Status | Actual guarantee |
| --- | --- | --- |
| JSON trace loaded | `VALID_TRACE` (internal) | Valid structure, DAG edges, bounded size. No mathematical meaning certified. |
| Concept found | `INTERPRETIVE` | A human tag or a lexical match suggested a concept. No semantics verified. |
| Backbone highlighted | `HEURISTIC_SELECTION` | High-ranked nodes according to a simple scoring formula. No minimality. |
| Hypothesis question | `OPEN_QUESTION` | A candidate for mathematical research; not a theorem or counterexample. |
| Lean accepted source | `FILE_ACCEPTED_BY_LEAN` | Local Lean invocation exited zero for the provided file; does not prove a human explanation equivalent. |

### Specific hazards

1. **Statement mismatch:** a formal Lean declaration may not represent the intended informal theorem. Only mathematical inspection can establish that intended correspondence.
2. **Axioms:** Lean accepts proofs conditional on declared/imported axioms. File acceptance does not assert axiom-free mathematics.
3. **Textual hole scanner:** `sorry` / `admit` check is conservative. It can reject comments/strings; it does not inspect imported sources or elaborate all possible elaborator behaviors.
4. **Source scanner:** unsupported syntax, multiline tactics, nested blocks and proof-state branches are not faithfully represented; its synthetic edges should not be interpreted as dependency truth.
5. **Evidence fields:** source pointers in JSON are supplied by the author; they are not checked against the source bytes.
6. **LLM integration:** none is required; any future LLM outputs must be labeled `INTERPRETIVE` until formally discharged.
7. **HTML sanitization:** the report escapes embedded data before inserting into HTML; the app does not load any remote code or execute arbitrary proof text.
8. **Verification scope:** `verify_file` is NOT a sandbox. Execute only trusted Lean files: macros and elaborators can execute during elaboration.

**Policy:** No green checkmark may be attached to a conceptual claim solely because an unrelated or partially associated Lean file was accepted.
