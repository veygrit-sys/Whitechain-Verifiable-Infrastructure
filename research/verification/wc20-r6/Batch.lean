import Std
namespace WC6
-- None means the entire response is withheld after a failed check.
def checked (f : α → Option β) : List α → Option (List β)
  | [] => some []
  | a::xs => do
    let b ← f a
    let ys ← checked f xs
    return b::ys
theorem complete (f : α → Option β) (xs : List α) :
    (checked f xs).isSome = true ↔ ∀ x ∈ xs, (f x).isSome = true := by
  induction xs with
  | nil => simp [checked]
  | cons a xs ih =>
    cases ha : f a <;> cases hs : checked f xs <;> simp_all [checked]
theorem chunk (f : α → Option β) (xs ys : List α) :
    checked f (xs ++ ys) = (do
      let a ← checked f xs
      let b ← checked f ys
      return a ++ b) := by
  induction xs with
  | nil => cases h : checked f ys <;> simp [checked,h]
  | cons x xs ih =>
    cases hx : f x <;> cases ha : checked f xs <;> cases hb : checked f ys <;>
      simp [checked,ih,hx,ha,hb]
theorem pointwise (f g : α → Option β) (h : ∀ a, f a = g a) (xs : List α) :
    checked f xs = checked g xs := by rw [funext h]
structure Row where
  gas : Nat
  price : Nat
  l1 : Nat
  total : Nat
def ok (r : Row) := r.gas * r.price + r.l1 == r.total
theorem total (xs : List Row) (h : xs.all ok = true) :
    (xs.map Row.total).sum = (xs.map (fun r => r.gas * r.price)).sum + (xs.map Row.l1).sum := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    simp only [List.all_cons,Bool.and_eq_true] at h
    have t := ih h.2
    have b : x.gas*x.price+x.l1 = x.total := by simpa [ok] using h.1
    simp only [List.map_cons,List.sum_cons]; omega
#print axioms complete
#print axioms chunk
#print axioms pointwise
#print axioms total
end WC6
