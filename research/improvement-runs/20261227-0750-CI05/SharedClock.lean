import Std.Tactic

def Starts (l1 r1 l2 r2 d s : Int) : Prop :=
  l1 ≤ s ∧ l2 ≤ s ∧ s + d ≤ r1 ∧ s + d ≤ r2

theorem commonShift (l1 r1 l2 r2 d c : Int) :
    (∃ s, Starts (l1+c) (r1+c) (l2+c) (r2+c) d s) ↔
    (∃ s, Starts l1 r1 l2 r2 d s) := by
  constructor
  · rintro ⟨s, h⟩
    refine ⟨s-c, ?_⟩
    unfold Starts at *
    obtain ⟨h1,h2,h3,h4⟩ := h
    exact ⟨by omega, by omega, by omega, by omega⟩
  · rintro ⟨s, h⟩
    refine ⟨s+c, ?_⟩
    unfold Starts at *
    obtain ⟨h1,h2,h3,h4⟩ := h
    exact ⟨by omega, by omega, by omega, by omega⟩

theorem fixedStartShared (l r d s c : Int) (hc : 0 ≤ c) :
    (∀ x : Int, -c ≤ x → x ≤ c → l+x ≤ s ∧ s+d ≤ r+x) ↔
    l+c ≤ s ∧ s+d ≤ r-c := by
  constructor
  · intro h
    exact ⟨(h c (by omega) (by omega)).1,
           by have hp := (h (-c) (by omega) (by omega)).2; omega⟩
  · rintro ⟨h1,h2⟩ x hx1 hx2
    exact ⟨by omega, by omega⟩

#print axioms commonShift
#print axioms fixedStartShared
