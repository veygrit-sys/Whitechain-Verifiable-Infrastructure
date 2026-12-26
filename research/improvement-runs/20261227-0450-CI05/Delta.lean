import Std
namespace Dictionary
def store {α : Type} [DecidableEq α] (base next : Option α) : Option (Option α) :=
  if base = next then none else some next

def applyEdit {α : Type} (base : Option α) (edit : Option (Option α)) : Option α :=
  edit.getD base

theorem prunePreservesResult {α : Type} [DecidableEq α] (base next : Option α) :
    applyEdit base (store base next) = next := by
  unfold applyEdit store
  split
  · rename_i h
    simpa using h
  · rfl

#print axioms prunePreservesResult
end Dictionary
