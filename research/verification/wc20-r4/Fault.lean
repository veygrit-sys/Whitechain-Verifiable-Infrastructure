-- Build Transfer.olean as in wc20-r3, then LEAN_PATH=formal:r3 lean -DwarningAsError=true r4/Fault.lean
import Transfer
namespace WC3
open Retry
variable {n : Nat}
theorem busyProjection (xs : List (Option (Event n))) (s : Ledger) :
    (busy specOne s xs).1 = (trace specOne s (xs.filterMap id)).1 := by
  induction xs generalizing s with
  | nil => rfl
  | cons e xs ih => cases e <;> simp [busy,trace,ih]

theorem durableProjection (xs : List (Option (Event n))) (t : Table)
    (hp : ∀ e, some e ∈ xs → 0 < e.req.2) :
    view (busy execOne t xs).1 = run (view t) (durable (xs.filterMap id)) := by
  exact (congrArg Prod.fst (refine xs t hp)).trans
    ((busyProjection xs (view t)).trans (project _ _))
#print axioms busyProjection
#print axioms durableProjection
theorem busySafety (xs : List (Option (Event n))) (t : Table)
    (hp : ∀ e, some e ∈ xs → 0 < e.req.2) :
    let accepted := logPaid (view t) (durable (xs.filterMap id))
    (accepted.map Prod.fst).Nodup ∧
    (busy execOne t xs).1.cash + (accepted.map Prod.snd).sum = t.cash := by
  have h := congrArg Ledger.balance (durableProjection xs t hp)
  exact ⟨uniqueLog _ _, (congrArg (fun b => b +
    ((logPaid (view t) (durable (xs.filterMap id))).map Prod.snd).sum) h).trans (sumBalance _ _)⟩
#print axioms busySafety
end WC3
