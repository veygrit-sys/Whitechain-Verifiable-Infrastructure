import Std
namespace WC
-- Exact conversion from finer to coarser units
theorem lossless (amount scale : Nat) (_hs : 0 < scale) :
    (∃ units, amount = scale * units) ↔ amount % scale = 0 := by
  constructor
  · rintro ⟨u, rfl⟩
    simp
  · intro h
    exact ⟨amount / scale, by simpa [h] using (Nat.mod_add_div amount scale).symm⟩

theorem insufficient : ∃ f : Bool → Bool, ((∀ x y, f x = f y → x = y) ∧ (∀ y, ∃ x, f x = y)) ∧
    ∃ before after : Bool → Nat, before true + before false ≠ after (f true) + after (f false) :=
  ⟨id, ⟨fun _ _ h => h, fun x => ⟨x,rfl⟩⟩, fun _ => 0, fun _ => 1, by decide⟩

theorem preserve (xs : List α) (f : α → β) (a : α → Nat) (b : β → Nat)
    (h : ∀ x, a x = b (f x)) :
    (xs.map a).sum = ((xs.map f).map b).sum := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp only [List.map_cons,List.sum_cons,h x,ih]

theorem clock (old newStart delay now : Nat)
    (h : old + delay ≤ now) (k : now < newStart + delay) :
    old + delay ≤ now ∧ ¬ newStart + delay ≤ now := ⟨h,Nat.not_le.mpr k⟩

theorem unionCost (shared overhead : Nat) :
    ∀ base : Nat, base + overhead < base + shared ↔ overhead < shared :=
  fun _ => Nat.add_lt_add_iff_left

#print axioms lossless
#print axioms insufficient
#print axioms preserve
#print axioms clock
#print axioms unionCost
end WC
