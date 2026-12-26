import Std
namespace WC2
def soul (v member revoked : Bool) := v && member && !revoked
def afford (bal amt gas price l1 : Nat) := decide (amt + gas*price + l1 ≤ bal)
def behind (h a : Nat) := decide (a < h)
def reconcile (qty : Nat) (xs : List Nat) := (qty - xs.sum, xs.sum - qty)
def ship (ok consent purpose : Bool) (old current now untilT : Nat) :=
  ok && consent && purpose && decide (old = current) && decide (now < untilT)
theorem revoke (v m : Bool) : soul v m true = false := by simp [soul]
theorem budget (b a g p f : Nat) :
    afford b a g p f = true ↔ g*p+f ≤ b ∧ a ≤ b-(g*p+f) := by
  simp [afford]; omega
theorem stale (h a : Nat) : behind h a = true ↔ ¬ h ≤ a := by simp [behind]
theorem conserved (q : Nat) (xs : List Nat) :
    (reconcile q xs).1 + xs.sum = q + (reconcile q xs).2 ∧
    ((reconcile q xs).1 = 0 ∨ (reconcile q xs).2 = 0) := by
  unfold reconcile; simp only; omega
theorem gate (b c p : Bool) (o n t u : Nat) :
    ship b c p o n t u = true ↔ b ∧ c ∧ p ∧ o = n ∧ t < u := by
  simp [ship,and_assoc]
#print axioms revoke
#print axioms budget
#print axioms stale
#print axioms conserved
#print axioms gate
end WC2
