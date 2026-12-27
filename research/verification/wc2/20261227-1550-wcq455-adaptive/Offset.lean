import Std

theorem commonOffset (l r m n duration bias : Int) :
    (∃ s : Int, l + bias ≤ s ∧ m + bias ≤ s ∧ s + duration ≤ r + bias ∧ s + duration ≤ n + bias) ↔
    (∃ s : Int, l ≤ s ∧ m ≤ s ∧ s + duration ≤ r ∧ s + duration ≤ n) := by
  constructor
  · rintro ⟨s, h1, h2, h3, h4⟩
    exact ⟨s - bias, by omega, by omega, by omega, by omega⟩
  · rintro ⟨s, h1, h2, h3, h4⟩
    exact ⟨s + bias, by omega, by omega, by omega, by omega⟩

#print axioms commonOffset
