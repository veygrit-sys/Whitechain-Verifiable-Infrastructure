import Retry
namespace Retry
abbrev Req := Nat × Nat
def ok (s : Ledger) (r : Req) : Bool :=
  decide (s.paid r.1 = none ∧ 0 < r.2 ∧ r.2 ≤ s.balance)
def step (s : Ledger) (r : Req) := pay s r.1 r.2
def run (s : Ledger) (xs : List Req) := xs.foldl step s
def logPaid (s : Ledger) : List Req → List Req
| [] => []
| r :: rs =>
  let rest := logPaid (step s r) rs
  if ok s r then r :: rest else rest

theorem persists (xs : List Req) (s : Ledger) (k v : Nat) (h : s.paid k = some v) :
    (run s xs).paid k = some v := by
  induction xs generalizing s with
  | nil => exact h
  | cons r rs ih => exact ih (step s r) (stable s k v r.1 r.2 h)

theorem freshLog (xs : List Req) (s : Ledger) (k : Nat)
    (h : k ∈ (logPaid s xs).map Prod.fst) : s.paid k = none := by
  induction xs generalizing s with
  | nil => simp [logPaid] at h
  | cons r rs ih =>
    have pull : k ∈ (logPaid (step s r) rs).map Prod.fst → s.paid k = none := by
      intro hm
      have he := ih (step s r) hm
      cases hk : s.paid k with
      | none => rfl
      | some v => exact absurd (stable s k v r.1 r.2 hk) (by change (step s r).paid k ≠ some v; rw [he]; simp)
    simp only [logPaid] at h
    split at h
    · rename_i ha
      simp only [List.map_cons,List.mem_cons] at h
      rcases h with h | h
      · subst k
        simp [ok] at ha
        exact ha.1
      · exact pull h
    · exact pull h

theorem uniqueLog (xs : List Req) (s : Ledger) :
    ((logPaid s xs).map Prod.fst).Nodup := by
  induction xs generalizing s with
  | nil => simp [logPaid]
  | cons r rs ih =>
    simp only [logPaid]
    split
    · rename_i h
      simp [ok] at h
      apply List.nodup_cons.mpr
      refine ⟨?_,ih _⟩
      intro hm
      have e := freshLog rs (step s r) r.1 hm
      simp [step,pay,h] at e
    · exact ih _

theorem sumBalance (xs : List Req) (s : Ledger) :
    (run s xs).balance + ((logPaid s xs).map Prod.snd).sum = s.balance := by
  induction xs generalizing s with
  | nil => simp [logPaid,run]
  | cons r rs ih =>
    have eq := ih (step s r)
    change (run (step s r) rs).balance + _ = _
    simp only [logPaid]
    split
    · rename_i h
      simp [ok] at h
      have e : (step s r).balance + r.2 = s.balance := conserved _ _ _ h
      simp only [List.map_cons,List.sum_cons]
      omega
    · rename_i h
      have hn : ¬ (s.paid r.1 = none ∧ 0 < r.2 ∧ r.2 ≤ s.balance) := by simpa [ok] using h
      exact eq.trans (by simp [step,pay,hn])

-- A persisted transaction has either the old or the committed state.
def recover (s : Ledger) (r : Req) (committed : Bool) :=
  if committed then step s r else s

theorem replaySuffix (s : Ledger) (r : Req) (b : Bool) (tail : List Req) :
    run (recover s r b) (r :: tail) = run s (r :: tail) := by
  cases b
  · rfl
  · change run (pay (pay s r.1 r.2) r.1 r.2) tail = run (pay s r.1 r.2) tail
    rw [retry]

#print axioms persists
#print axioms freshLog
#print axioms uniqueLog
#print axioms sumBalance
#print axioms replaySuffix

-- Each request may stop before acknowledgement and is retried immediately.
def interrupted (s : Ledger) : List (Req × Bool) → Ledger
| [] => s
| (r,b) :: rest => interrupted (step (recover s r b) r) rest

theorem allRetries (xs : List (Req × Bool)) (s : Ledger) :
    interrupted s xs = run s (xs.map Prod.fst) := by
  induction xs generalizing s with
  | nil => rfl
  | cons x xs ih =>
    obtain ⟨r,b⟩ := x
    have he : step (recover s r b) r = step s r := replaySuffix s r b []
    rw [interrupted, he, ih]
    rfl

-- A conflicting request between rollback and retry can win.
def initial : Ledger := ⟨10,fun _ => none⟩
theorem conflictOrder :
    (run initial [(1,4),(1,5)]).balance = 6 ∧
    (run initial [(1,5),(1,4)]).balance = 5 := by decide

#print axioms allRetries
#print axioms conflictOrder
end Retry
