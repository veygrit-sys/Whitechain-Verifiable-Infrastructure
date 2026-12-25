import Std
namespace Retry
structure Ledger where
  balance : Nat
  paid : Nat → Option Nat

def pay (s : Ledger) (k v : Nat) : Ledger :=
  if s.paid k = none ∧ 0 < v ∧ v ≤ s.balance then
    ⟨s.balance - v, fun i => if i = k then some v else s.paid i⟩
  else s

theorem boundKey (s : Ledger) (k v w : Nat) (h : s.paid k = some v) :
    pay s k w = s := by simp [pay,h]

theorem stable (s : Ledger) (k v i w : Nat) (h : s.paid k = some v) :
    (pay s i w).paid k = some v := by
  by_cases hi : k = i
  · subst i
    rw [boundKey s k v w h, h]
  · unfold pay
    split <;> simp [hi,h]

theorem retry (s : Ledger) (k v : Nat) :
    pay (pay s k v) k v = pay s k v := by
  by_cases h : s.paid k = none ∧ 0 < v ∧ v ≤ s.balance
  · apply boundKey _ _ v
    simp [pay,h]
  · simp [pay,h]

theorem conserved (s : Ledger) (k v : Nat)
    (h : s.paid k = none ∧ 0 < v ∧ v ≤ s.balance) :
    (pay s k v).balance + v = s.balance := by
  simp [pay,h,Nat.sub_add_cancel h.2.2]

#print axioms boundKey
#print axioms stable
#print axioms retry
#print axioms conserved
end Retry
