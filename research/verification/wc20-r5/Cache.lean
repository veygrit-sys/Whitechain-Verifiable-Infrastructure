import Std
namespace WC5
-- Abstract immutable node in fast/verify.rs. No injectivity assumption.
structure Node (A D : Type) where
  bytes : A
  digest : D
variable {A D : Type} [DecidableEq D] (hash : A → D)
def refresh (old : Node A D) : Option A → Node A D
  | none => old
  | some x => ⟨x,hash x⟩
def valid (n : Node A D) := n.digest = hash n.bytes
omit [DecidableEq D] in
theorem refreshValid (n : Node A D) (ok : valid hash n) (p : Option A) :
    valid hash (refresh hash n p) := by
  cases p
  · exact ok
  · rfl
def run (cached : Bool) (n : Node A D) : List (Option A × D) → Bool
  | [] => true
  | (p,expected) :: tail =>
    let next := refresh hash n p
    let check := if cached then next.digest else hash next.bytes
    decide (check = expected) && run cached next tail
theorem refine (n : Node A D) (ok : valid hash n) (xs : List (Option A × D)) :
    run hash true n xs = run hash false n xs := by
  induction xs generalizing n with
  | nil => rfl
  | cons hd tail ih =>
    obtain ⟨p,d⟩ := hd
    have v := refreshValid hash n ok p
    have h := ih _ v
    unfold valid at v
    simp [run,v,h]
def fee (gas price l1 : Nat) := gas * price + l1
theorem charge (gas price l1 actual : Nat) :
    fee gas price l1 = actual ↔ gas*price ≤ actual ∧ actual-gas*price=l1 := by
  unfold fee; omega
def resume (full : A) (delta : Option A) := delta.getD full
theorem recover (target full : A) (d : Option A)
    (f : full = target) (good : ∀ a, d = some a → a = target) :
    resume full d = target := by
  cases d with
  | none => exact f
  | some a => exact good a rfl
#print axioms refreshValid
#print axioms refine
#print axioms charge
#print axioms recover
end WC5
