import Std

def step (p q n : Nat) : Nat := (p * n) / q

theorem stepShift (p q n k : Nat) (hq : 0 < q) :
    step p q (n + q * k) = step p q n + p * k := by
  unfold step
  rw [Nat.mul_add, Nat.mul_left_comm p q k, Nat.add_mul_div_left _ _ hq]

theorem orderPeriod (p q r s n : Nat) (hq : 0 < q) (hs : 0 < s) :
    (step r s (step p q (n + q * s)) = step p q (step r s (n + q * s))) ↔
      (step r s (step p q n) = step p q (step r s n)) := by
  have a := stepShift p q n s hq
  have b : step r s (n + q * s) = step r s n + r * q := by
    rw [Nat.mul_comm q s, stepShift r s n q hs]
  rw [a, b, Nat.mul_comm p s, Nat.mul_comm r q]
  rw [stepShift r s (step p q n) p hs, stepShift p q (step r s n) r hq]
  rw [Nat.mul_comm r p]
  omega

theorem orderPeriodMultiple (p q r s n k : Nat) (hq : 0 < q) (hs : 0 < s) :
    (step r s (step p q (n + q * s * k)) = step p q (step r s (n + q * s * k))) ↔
      (step r s (step p q n) = step p q (step r s n)) := by
  induction k with
  | zero => simp
  | succ k ih =>
    rw [Nat.mul_succ, ← Nat.add_assoc]
    exact (orderPeriod p q r s (n + q * s * k) hq hs).trans ih

theorem orderPeriodResidue (p q r s n : Nat) (hq : 0 < q) (hs : 0 < s) :
    (step r s (step p q n) = step p q (step r s n)) ↔
      (step r s (step p q (n % (q * s))) = step p q (step r s (n % (q * s)))) := by
  have h := orderPeriodMultiple p q r s (n % (q * s)) (n / (q * s)) hq hs
  rw [Nat.mod_add_div] at h
  exact h

#print axioms stepShift
#print axioms orderPeriod
#print axioms orderPeriodResidue
