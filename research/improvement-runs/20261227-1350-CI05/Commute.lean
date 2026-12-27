import Std
def edit {A : Type} (current : Option A) (patch : Option (Option A)) :=
  patch.getD current
theorem edits_commute_iff {A : Type} (base : Option A) (p q : Option (Option A)) :
    edit (edit base p) q = edit (edit base q) p ↔
    ∀ a b, p = some a → q = some b → a = b := by
  cases p <;> cases q <;> simp [edit, eq_comm]
#print axioms edits_commute_iff
