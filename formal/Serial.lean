import History
namespace Retry
structure Table where
  cash : Nat
  rows : List Req

def view (t : Table) : Ledger := ⟨t.cash, fun k => t.rows.lookup k⟩
inductive Result where
  | accepted | retry | conflict | insufficient | lost
  deriving Repr, DecidableEq
inductive Cut where
  | beforeCommit | afterCommit | normal
  deriving DecidableEq
structure Event (n : Nat) where
  worker : Fin n
  req : Req
  cut : Cut

def sql (t : Table) (r : Req) : Table × Result :=
  match t.rows.lookup r.1 with
  | some v => (t, if v = r.2 then .retry else .conflict)
  | none => if r.2 ≤ t.cash then (⟨t.cash-r.2,r::t.rows⟩,.accepted)
            else (t,.insufficient)

def answer (s : Ledger) (r : Req) : Result :=
  if ok s r then .accepted else
  if s.paid r.1 = none then .insufficient else
  if s.paid r.1 = some r.2 then .retry else .conflict

theorem sqlRefines (t : Table) (r : Req) (hp : 0 < r.2) :
    (view (sql t r).1, (sql t r).2) = (step (view t) r,answer (view t) r) := by
  cases h : t.rows.lookup r.1 with
  | some v => simp [sql,view,answer,step,pay,ok,h]
  | none =>
    by_cases hb : r.2 ≤ t.cash
    · simp [sql,view,answer,step,pay,ok,h,hp,hb]
      funext i
      by_cases hi : i = r.1
      · simp [List.lookup,hi]
      · simp [List.lookup,hi,beq_eq_false_iff_ne.mpr hi]
    · simp [sql,view,answer,step,pay,ok,h,hp,hb]

variable {n : Nat}
def execOne (t : Table) (e : Event n) : Table × Result :=
  match e.cut with
  | .beforeCommit => (t,.lost)
  | .afterCommit => ((sql t e.req).1,.lost)
  | .normal => sql t e.req

def specOne (s : Ledger) (e : Event n) : Ledger × Result :=
  (if e.cut = .beforeCommit then s else step s e.req,
   if e.cut = .normal then answer s e.req else .lost)

theorem cutRefines (t : Table) (e : Event n) (hp : 0 < e.req.2) :
    (view (execOne t e).1,(execOne t e).2) = specOne (view t) e := by
  have h := sqlRefines t e.req hp
  simp only [Prod.mk.injEq] at h
  cases hc : e.cut <;> simp [execOne,specOne,hc,h.1,h.2]

def trace {α : Type} (f : α → Event n → α × Result) (s : α) :
    List (Event n) → α × List Result
  | [] => (s,[])
  | e::es =>
    let a := f s e
    let b := trace f a.1 es
    (b.1,a.2::b.2)

theorem traceRefines (es : List (Event n)) (t : Table) (hp : ∀ e ∈ es, 0 < e.req.2) :
    (view (trace execOne t es).1,(trace execOne t es).2) = trace specOne (view t) es := by
  induction es generalizing t with
  | nil => rfl
  | cons e es ih =>
    have h := cutRefines t e (hp e (by simp))
    have b := ih (execOne t e).1 (fun x hx => hp x (by simp [hx]))
    simp only [trace,← h]
    rw [← b]

def durable (es : List (Event n)) :=
  (es.filter (fun e => e.cut != .beforeCommit)).map Event.req

theorem project (es : List (Event n)) (s : Ledger) :
    (trace specOne s es).1 = run s (durable es) := by
  induction es generalizing s with
  | nil => rfl
  | cons e es ih =>
    simp only [trace,ih]
    cases hc : e.cut <;> simp [specOne,hc,durable,run]

theorem safeHistory (es : List (Event n)) (t : Table) (hp : ∀ e ∈ es, 0 < e.req.2) :
    let accepted := logPaid (view t) (durable es)
    (accepted.map Prod.fst).Nodup ∧
    (trace execOne t es).1.cash + (accepted.map Prod.snd).sum = t.cash := by
  have h := congrArg Prod.fst (traceRefines es t hp)
  change view (trace execOne t es).1 = _ at h
  rw [project] at h
  exact ⟨uniqueLog _ _, (congrArg (fun s : Ledger => s.balance + ((logPaid (view t) (durable es)).map Prod.snd).sum) h).trans (sumBalance _ _)⟩
#print axioms sqlRefines
#print axioms cutRefines
#print axioms traceRefines
#print axioms project
#print axioms safeHistory
end Retry
