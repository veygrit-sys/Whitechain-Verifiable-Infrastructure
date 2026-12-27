import Std

theorem two_windows (l₁ r₁ l₂ r₂ d : Int) :
    (∃ s : Int, l₁ ≤ s ∧ l₂ ≤ s ∧ s+d ≤ r₁ ∧ s+d ≤ r₂) ↔
    (l₁+d ≤ r₁ ∧ l₁+d ≤ r₂ ∧ l₂+d ≤ r₁ ∧ l₂+d ≤ r₂) := by
  constructor
  · rintro ⟨s, h₁, h₂, h₃, h₄⟩
    omega
  · rintro ⟨h₁, h₂, h₃, h₄⟩
    by_cases h : l₁ ≤ l₂
    · exact ⟨l₂, h, by omega, h₃, h₄⟩
    · exact ⟨l₁, by omega, by omega, h₁, h₂⟩

#print axioms two_windows
