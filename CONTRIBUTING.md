# Contributing

ProofScope aims to become an interpretable research instrument linking formal derivations to mathematical insight.

1. Open a clear issue describing the exact mathematical or engineering gap.
2. Write small, falsifiable tests before expanding interpretation rules.
3. Add mathematical examples with provenance (`curated` is fine; never relabel as certified).
4. Never present a checker result as validation of a conceptual explanation.
5. Use `python -m unittest discover -s tests -v` before submitting code.

Especially welcome: Lean 4 extractor patches backed by version-pinned integration tests, segmentation algorithms, counterexample engines, and mathematical evaluation suites.
