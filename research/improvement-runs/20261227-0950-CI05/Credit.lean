import Std.Tactic
theorem feasible_two_debits (balance first refund second : Int)
    (h : 0 ≤ refund) :
    (0 ≤ balance-first ∧ 0 ≤ balance-first+refund ∧
      0 ≤ balance-first+refund-second) ↔
      first ≤ balance ∧ first+second-refund ≤ balance := by omega
#print axioms feasible_two_debits
