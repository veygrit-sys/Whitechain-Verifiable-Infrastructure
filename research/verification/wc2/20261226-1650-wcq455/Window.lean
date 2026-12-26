import Std

theorem fitWindow (l₁ l₂ r₁ r₂ duration : Nat) :
    (∃ start : Nat, l₁ ≤ start ∧ l₂ ≤ start ∧
        start + duration ≤ r₁ ∧ start + duration ≤ r₂) ↔
      max l₁ l₂ + duration ≤ min r₁ r₂ := by
  constructor
  · rintro ⟨start, h₁, h₂, h₃, h₄⟩
    have lower := Nat.max_le.2 ⟨h₁, h₂⟩
    have upper := Nat.le_min.2 ⟨h₃, h₄⟩
    exact Nat.le_trans (Nat.add_le_add_right lower _) upper
  · intro h
    exact ⟨max l₁ l₂, Nat.le_max_left .., Nat.le_max_right ..,
      Nat.le_trans h (Nat.min_le_left ..), Nat.le_trans h (Nat.min_le_right ..)⟩

#print axioms fitWindow
