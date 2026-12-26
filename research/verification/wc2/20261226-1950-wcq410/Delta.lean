import Std

def changed {A : Type} [DecidableEq A] (old new : Option A) : Option (Option A) :=
  if old = new then none else some new

theorem changedRoundTrip {A : Type} [DecidableEq A] (old new : Option A) :
    (changed old new).getD old = new := by
  by_cases h : old = new
  · simp [changed, h]
  · simp [changed, h]

theorem changedNecessary {A : Type} (old new : Option A) (edit : Option (Option A))
    (h : edit.getD old = new) (hne : old ≠ new) : edit ≠ none := by
  intro he
  subst edit
  exact hne h

#print axioms changedRoundTrip
#print axioms changedNecessary
