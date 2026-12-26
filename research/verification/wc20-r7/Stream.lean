import Std
namespace WC7
-- Model an immutable digest table. An arbitrary collision of indices is allowed.
variable {A D : Type} [DecidableEq A]
def step (h : A → D) (idx : A → Nat) (tab : Nat → A × D) (x : A) :=
  let y := tab (idx x)
  let value := if y.1 = x then y.2 else h x
  (fun i => if i = idx x then (x,value) else tab i, value)
def valid (h : A → D) (tab : Nat → A × D) := ∀ i, (tab i).2 = h (tab i).1
theorem stepOK (h : A → D) (idx : A → Nat) (tab : Nat → A × D)
    (ok : valid h tab) (x : A) :
    valid h (step h idx tab x).1 ∧ (step h idx tab x).2 = h x := by
  have hv : (if (tab (idx x)).1 = x then (tab (idx x)).2 else h x) = h x := by
    split
    · rename_i e; exact (ok _).trans (congrArg h e)
    · rfl
  constructor
  · intro i
    by_cases e : i = idx x
    · simp [step,e,hv]
    · simpa [step,e] using ok i
  · exact hv

def stream (h : A → D) (idx : A → Nat) (tab : Nat → A × D) : List A → List D
  | [] => []
  | x::xs => let r := step h idx tab x; r.2 :: stream h idx r.1 xs
theorem streamOK (h : A → D) (idx : A → Nat) (tab : Nat → A × D)
    (ok : valid h tab) (xs : List A) : stream h idx tab xs = xs.map h := by
  induction xs generalizing tab with
  | nil => rfl
  | cons x xs ih =>
    obtain ⟨a,b⟩ := stepOK h idx tab ok x
    simp only [stream,b,ih _ a,List.map_cons]
-- Round robin indexes address a FIFO by worker and position.
theorem route (n i : Nat) (hn : 0<n) :
    i%n<n ∧ i/n*n+i%n=i := by
  exact ⟨Nat.mod_lt i hn, by rw [Nat.mul_comm,Nat.div_add_mod]⟩
theorem noAlias (n i j : Nat) (hn : 0<n) (a : i%n=j%n) (b : i/n=j/n) : i=j := by
  calc
    i = i/n*n+i%n := (route n i hn).2.symm
    _ = j/n*n+j%n := by rw [a,b]
    _ = j := (route n j hn).2
omit [DecidableEq A] in
theorem ordered (n : Nat) (hn : 0<n) (source : Nat → A) (f : A → D)
    (worker : Nat → Nat → D) (fifo : ∀ r<n, ∀ q, worker r q = f (source (q*n+r))) (i : Nat) :
    worker (i%n) (i/n) = f (source i) := by
  rw [fifo _ (route n i hn).1, (route n i hn).2]
#print axioms stepOK
#print axioms streamOK
#print axioms route
#print axioms noAlias
#print axioms ordered
end WC7
