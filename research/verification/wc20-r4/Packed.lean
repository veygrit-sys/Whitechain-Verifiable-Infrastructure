-- Lean 4.30. Abstract verify.rs::restore after mask expansion and grouping
-- into fixed-size words. Slots are in ascending index order. No RLP claim.
import Std
namespace Packed
abbrev Word32 := Vector UInt8 32
abbrev Slot := Option Word32
inductive Op where
 | keep (old : Slot)
 | clear
 | read
def tag : Slot × Slot → Op
 | (x,y) => if x = y then .keep x else if y.isSome then .read else .clear
def emit : Slot × Slot → Slot
 | (x,y) => if x = y then none else y
def unpack : List Op → List Word32 → Option (List Slot)
 | [], [] => some []
 | [], _::_ => none
 | .keep x :: ops, ws => (unpack ops ws).map (x :: ·)
 | .clear :: ops, ws => (unpack ops ws).map (none :: ·)
 | .read :: _, [] => none
 | .read :: ops, w::ws => (unpack ops ws).map (some w :: ·)
theorem correct (pairs : List (Slot × Slot)) :
    unpack (pairs.map tag) (pairs.filterMap emit) = some (pairs.map Prod.snd) := by
  induction pairs with
  | nil => rfl
  | cons p ps ih =>
    obtain ⟨x,y⟩ := p
    by_cases h : x = y
    · subst x; simp [tag,emit,unpack,ih]
    · cases y <;> simp [tag,emit,h,unpack,ih]
def count : List Op → Nat
 | [] => 0
 | .read :: ops => count ops + 1
 | _ :: ops => count ops
theorem exactConsumption (ops : List Op) (ws : List Word32) :
    (unpack ops ws).isSome = true ↔ ws.length = count ops := by
  induction ops generalizing ws with
  | nil => cases ws <;> simp [unpack,count]
  | cons op ops ih =>
    cases op with
    | read => cases ws <;> simp [unpack,count,ih]
    | keep x => simp [unpack,count,ih]
    | clear => simp [unpack,count,ih]
#print axioms correct
#print axioms exactConsumption
end Packed
