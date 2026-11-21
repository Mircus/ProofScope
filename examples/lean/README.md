# Lean checks

`RotateAdd.lean` uses only Lean's `Init` library and is intended to compile with the Lean 4 toolchain installed locally. Run `lean RotateAdd.lean` or `lake env lean RotateAdd.lean` (from inside a Lake project).

ProofScope does not currently introspect elaborated Lean expressions. Its `scan` command reads source text heuristically. A successfully typechecked file **does not** certify a `trace.json` as a faithful model of the proof.
