import Std
namespace WC7
def agrees (ref impl : List String) : Bool := decide (ref = impl)
theorem exactTrace {ref impl : List String} (h : agrees ref impl = true) (i : Nat) :
    ref.length = impl.length ∧ ref[i]? = impl[i]? := by
  have e : ref = impl := of_decide_eq_true h
  subst impl
  exact ⟨rfl,rfl⟩
#print axioms exactTrace
end WC7
def main (args : List String) : IO Unit := do
  let [a,b] := args | throw (IO.userError "two paths")
  let ref := (← IO.FS.lines a).toList
  let impl := (← IO.FS.lines b).toList
  unless ref.length == 540 && WC7.agrees ref impl do
    throw (IO.userError "trace mismatch")
  IO.println "540 ordered canonical responses identical"
