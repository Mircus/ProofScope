# Lean checks

Two small files, pinned to Lean 4.19.0 by `lean-toolchain` in this directory:

- `RotateAdd.lean`: the theorem behind `examples/traces/rotate_add.trace.json`.
- `SwapConjunction.lean`: the microcase of the paper (Section 4.7).

Both use only Lean's core library. With elan installed, run `proofscope check <file> --checker lean` from the repository root, or `lean <file>` from this directory. CI checks both files.

ProofScope does not introspect elaborated Lean expressions. Its `scan` command reads source text heuristically. A successfully typechecked file **does not** certify a `trace.json` as a faithful model of the proof.
