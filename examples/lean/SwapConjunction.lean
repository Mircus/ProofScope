-- The microcase of the ProofScope paper (Section "An exact microcase"),
-- checked as an actual Lean 4 file. The conceptual reading
-- ("deconstruct, then reconstruct in reverse order") is NOT certified by Lean.
theorem swap_conjunction (P Q : Prop) : P /\ Q -> Q /\ P := by
  intro h
  exact And.intro h.right h.left
