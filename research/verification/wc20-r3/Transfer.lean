import Serial
namespace WC3
theorem permSum {xs ys : List Nat} (p : xs.Perm ys) : xs.sum = ys.sum := by
  induction p with
  | nil => rfl
  | cons _ _ ih => simp [ih]
  | swap x y zs => simp only [List.sum_cons]; omega
  | trans _ _ ih jh => exact ih.trans jh
#print axioms permSum
theorem migration (old : List α) (new : List β) (f : α → β)
    (a : α → Nat) (b : β → Nat) (cover : (old.map f).Perm new)
    (same : ∀ x ∈ old, b (f x) = a x) :
    (old.map a).sum = (new.map b).sum := by
  have e : old.map a = (old.map f).map b := by
    rw [List.map_map]
    exact List.map_congr_left (fun x hx => (same x hx).symm)
  rw [e]
  exact permSum (cover.map b)

theorem pending (locked issued transit released : Nat)
    (bal : locked = issued + transit) (h : released ≤ transit) :
    locked = (issued + released) + (transit - released) := by omega

theorem stale (proofHeight outputHeight : Nat) (h : outputHeight < proofHeight) :
    ¬ proofHeight ≤ outputHeight := Nat.not_le.mpr h

open Retry
variable {n : Nat}
-- none is a busy return before starting a transaction
def busy {α : Type} (f : α → Event n → α × Result) (s : α) :
    List (Option (Event n)) → α × List (Option Result)
  | [] => (s,[])
  | none :: xs => let z := busy f s xs; (z.1, none :: z.2)
  | some e :: xs => let z := busy f (f s e).1 xs; (z.1, some (f s e).2 :: z.2)

theorem refine (xs : List (Option (Event n))) (t : Table)
    (hp : ∀ e, some e ∈ xs → 0 < e.req.2) :
    (view (busy execOne t xs).1, (busy execOne t xs).2) =
      busy specOne (view t) xs := by
  induction xs generalizing t with
  | nil => rfl
  | cons a xs ih =>
    have tail := fun (u : Table) => ih u (fun e he => hp e (List.mem_cons_of_mem _ he))
    cases a with
    | none => simp only [busy, ← tail t]
    | some e =>
      have h := cutRefines t e (hp e (by simp))
      simp only [busy, ← h, ← tail (execOne t e).1]
#print axioms migration
#print axioms pending
#print axioms stale
#print axioms refine
end WC3
