import Std.Tactic

theorem gridUpper (p q r residue fraction : Nat)
    (hResidue : residue < q) (hFraction : fraction < r) :
    (r * residue + p * fraction) / (q * r) ≤
    (r * (q-1) + p * (r-1)) / (q * r) := by
  have h₁ : residue ≤ q-1 := by omega
  have h₂ : fraction ≤ r-1 := by omega
  apply Nat.div_le_div_right
  exact Nat.add_le_add (Nat.mul_le_mul_left r h₁) (Nat.mul_le_mul_left p h₂)

#print axioms gridUpper
