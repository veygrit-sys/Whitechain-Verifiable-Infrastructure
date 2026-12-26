import Std

theorem sharedBudget (limit first second : Nat) :
    first + second ≤ limit ↔ first ≤ limit ∧ second ≤ limit - first := by omega

#print axioms sharedBudget
