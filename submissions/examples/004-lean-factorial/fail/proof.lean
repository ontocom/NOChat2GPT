def fact : Nat → Nat
  | 0 => 1
  | n + 1 => (n + 1) * fact n

theorem fact_five : fact 5 = 120 := by
  sorry
