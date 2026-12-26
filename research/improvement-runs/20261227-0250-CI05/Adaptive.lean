import Std
namespace Delivery
theorem adaptiveWindow (l1 r1 l2 r2 e1 e2 d : Int)
    (nonneg1 : 0 ≤ e1) (nonneg2 : 0 ≤ e2) :
    (∀ x y : Int, -e1 ≤ x → x ≤ e1 → -e2 ≤ y → y ≤ e2 →
      ∃ s : Int, l1 + x ≤ s ∧ l2 + y ≤ s ∧ s + d ≤ r1 + x ∧ s + d ≤ r2 + y) ↔
    (l1 + d ≤ r1 ∧ l2 + d ≤ r2 ∧
     l1 + e1 + d ≤ r2 - e2 ∧ l2 + e2 + d ≤ r1 - e1) := by
  constructor
  · intro h
    obtain ⟨s, ha, hb, hc, hd⟩ := h e1 (-e2) (by omega) (by omega) (by omega) (by omega)
    obtain ⟨t, he, hf, hg, hh⟩ := h (-e1) e2 (by omega) (by omega) (by omega) (by omega)
    exact ⟨by omega, by omega, by omega, by omega⟩
  · rintro ⟨h1,h2,h3,h4⟩ x y xlo xhi ylo yhi
    rcases Int.le_total (l1 + x) (l2 + y) with order | order
    · exact ⟨l2 + y, order, by omega, by omega, by omega⟩
    · exact ⟨l1 + x, by omega, order, by omega, by omega⟩
#print axioms adaptiveWindow
end Delivery
