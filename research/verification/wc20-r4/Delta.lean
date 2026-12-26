import Std
namespace WC4
-- An explicit deletion is different from an unchanged child.
inductive Patch (α : Type) where
 | keep | erase | put (value : α)
def applyOne {α} (x : Option α) : Patch α → Option α
 | .keep => x
 | .erase => none
 | .put y => some y
def diff {α} [DecidableEq α] (x y : Option α) : Patch α :=
 if x = y then .keep else match y with | none => .erase | some v => .put v
theorem restore {α} [DecidableEq α] (x y : Option α) :
 applyOne x (diff x y) = y := by
 by_cases h : x = y
 · simp [diff,h,applyOne]
 · cases y <;> simp [diff,h,applyOne]

def branch (x : Fin 16 → Option Nat) (m l : Fin 16 → Bool)
    (v : Fin 16 → Nat) (i : Fin 16) :=
 if m i then (if l i then some (v i) else none) else x i
theorem mask_refines (x y : Fin 16 → Option Nat) :
 branch x (fun i => decide (x i ≠ y i)) (fun i => (y i).isSome)
   (fun i => (y i).getD 0) = y := by
 funext i
 by_cases h : x i = y i
 · simp [branch,h]
 · cases e : y i <;> simp [branch,e,e ▸ h] <;> grind

def replay {α} [DecidableEq α] (x : Option α) : List (Option α) → List (Option α)
 | [] => []
 | y::ys => let z := applyOne x (diff x y); z :: replay z ys
theorem trace {α} [DecidableEq α] (x : Option α) (ys : List (Option α)) :
 replay x ys = ys := by
 induction ys generalizing x with
 | nil => rfl
 | cons y ys ih => simp [replay,restore,ih]
theorem halves (a b c d : BitVec 128) :
 ((a ^^^ b) = 0 ∧ (c ^^^ d) = 0) ↔ (a = b ∧ c = d) := by bv_decide
#print axioms restore
#print axioms mask_refines
#print axioms trace
#print axioms halves
end WC4
