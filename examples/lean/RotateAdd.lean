import Init

-- Small formally checkable example to test the Lean bridge. The conceptual
-- annotations are NOT guaranteed by the Lean kernel.
theorem rotate_add (a b c : Nat) : a + (b + c) = b + (a + c) := by
  calc
    a + (b + c) = (a + b) + c := (Nat.add_assoc a b c).symm
    _ = (b + a) + c := by rw [Nat.add_comm a b]
    _ = b + (a + c) := Nat.add_assoc b a c
