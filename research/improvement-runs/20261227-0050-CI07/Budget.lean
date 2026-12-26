import Std
theorem affordableWithCredit (b f c g : Int) :
    (f ≤ b ∧ g ≤ b - f + c) ↔ max f (f + g - c) ≤ b := by omega
#print axioms affordableWithCredit
