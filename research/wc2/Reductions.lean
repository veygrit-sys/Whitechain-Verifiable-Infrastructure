import Rules
namespace WC2
-- WCQ-416,417. A single credit is the known under/over split.
theorem single (q x : Nat) : reconcile q [x] = (q-x,x-q) := by simp [reconcile]
-- Arbitrary partition, assuming no repeated or unassigned entries.
theorem merge (q : Nat) (xs ys : List Nat) :
    reconcile q (xs ++ ys) = reconcile q [xs.sum + ys.sum] := by
  simp [reconcile]
-- WCQ-451 and WCQ-587 are dual bounds.
theorem window (l r a b t : Nat) :
    (max l r ≤ t ∧ t < min a b) ↔
    (l ≤ t ∧ t < a ∧ r ≤ t ∧ t < b) := by omega
-- WCQ-396/587 class. Separate thresholds on the same clock.
theorem clocks (a b t : Nat) :
    max a b ≤ t ↔ (a ≤ t ∧ b ≤ t) := by omega
-- WCQ-571..573
theorem chunks (n : Nat) : (n/16)*16+n%16=n ∧ n%16<16 := by omega
-- WCQ-494. Rates are illustrative, not production levels.
def grow (n pct : Nat) := n + n*pct/100
theorem orderMatters : grow (grow 3 50) 25 = 5 ∧ grow (grow 3 25) 50 = 4 := by decide
def capacity (n k : Nat) := (n+k-1)/k
theorem leastGroups (n k m : Nat) (hk : 0 < k) :
    capacity n k ≤ m ↔ n ≤ m*k := by
  unfold capacity
  rw [← Nat.lt_succ_iff, Nat.div_lt_iff_lt_mul hk, Nat.succ_mul]
  omega
#print axioms single
#print axioms merge
#print axioms window
#print axioms clocks
#print axioms chunks
#print axioms orderMatters
#print axioms leastGroups
end WC2
