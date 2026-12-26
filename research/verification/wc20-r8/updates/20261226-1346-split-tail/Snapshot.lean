import Std

theorem uniqueRange (k c : Nat) : (k < c ∨ c ≤ k) ∧ ¬ (k < c ∧ c ≤ k) := by omega

def shard {Key : Type} (within base : Key → Bool) (updates : Key → Option Bool) (k : Key) :=
  if within k then (updates k).getD (base k) else false

theorem splitUpdate {Key : Type} (low base : Key → Bool)
    (updates : Key → Option Bool) (k : Key) :
    (shard low base updates k || shard (fun a => !(low a)) base updates k)
      = (updates k).getD (base k) := by
  cases h : low k <;> simp [shard, h]

#print axioms uniqueRange
#print axioms splitUpdate
