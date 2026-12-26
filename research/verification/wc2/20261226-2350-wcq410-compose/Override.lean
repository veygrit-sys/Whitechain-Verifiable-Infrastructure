import Std
def updateOrKeep {α : Type} (x : α) (change : Option α) := change.getD x
theorem composeEdits {α : Type} (x : α) (p q : Option α) :
    updateOrKeep (updateOrKeep x p) q = updateOrKeep x (q.or p) := by
  cases q <;> rfl
#print axioms composeEdits
