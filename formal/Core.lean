import Std

namespace Whitechain

-- Abstract safety lemmas; none authenticates Ethereum consensus or refines deployed code.
structure Domain where
  chain : Nat
  root : Nat
  version : Nat
  deriving DecidableEq

def accepted (expected actual : Domain) : Prop := expected = actual

theorem chainBinding (x y : Domain) (h : accepted x y) : x.chain = y.chain := by
  cases h
  rfl

theorem rootBinding (x y : Domain) (h : accepted x y) : x.root = y.root := by
  cases h
  rfl

theorem versionBinding (x y : Domain) (h : accepted x y) : x.version = y.version := by
  cases h
  rfl

theorem composePredicate {α : Type} (x : α) (P Q : α → Prop)
    (hp : P x) (hq : Q x) : P x ∧ Q x := ⟨hp, hq⟩

-- Byte/node lookup encoded as an index. Assumes a lossless dictionary.
theorem losslessLookup {α β : Type} (enc : α → β) (dec : β → α)
    (h : ∀ x, dec (enc x) = x) (verify : α → Bool) (x : α) :
    verify (dec (enc x)) = verify x := by rw [h]

theorem restoreFromExactDelta (base target : Nat) (h : base ≤ target) :
    base + (target - base) = target := by omega

theorem mismatchRejected (x y : Domain) (h : x.root ≠ y.root) : ¬ accepted x y := by
  intro a
  exact h (rootBinding x y a)

theorem migrationSumTwo (oldA oldB newA newB : Nat)
    (ha : oldA = newA) (hb : oldB = newB) :
    oldA + oldB = newA + newB := by omega

theorem conservation (a b v : Nat) (h : v ≤ a) :
    (a - v) + (b + v) = a + b := by omega

theorem noNegativeDebit (balance amount : Nat) (h : amount ≤ balance) :
    (balance - amount) + amount = balance := by omega

-- Unique consumption: model is a set of IDs, atomic insert at this abstraction boundary.
def consume (used : Nat → Prop) (id : Nat) : Nat → Prop :=
  fun x => used x ∨ x = id
def fresh (used : Nat → Prop) (id : Nat) : Prop := ¬ used id

theorem consumedNotFresh (used : Nat → Prop) (id : Nat) :
    ¬ fresh (consume used id) id := by
  intro h
  exact h (Or.inr rfl)

theorem consumePreserves (used : Nat → Prop) (id x : Nat) (h : used x) :
    consume used id x := Or.inl h

theorem consumeIdempotent (used : Nat → Prop) (id x : Nat) :
    consume (consume used id) id x ↔ consume used id x := by
  constructor
  · intro h
    rcases h with h | h
    · exact h
    · exact Or.inr h
  · intro h
    exact Or.inl h

theorem consumeCommutes (used : Nat → Prop) (a b x : Nat) :
    consume (consume used a) b x ↔ consume (consume used b) a x := by
  simp only [consume]
  constructor
  · intro h
    rcases h with (h | h) | h
    · exact Or.inl (Or.inl h)
    · exact Or.inr h
    · exact Or.inl (Or.inr h)
  · intro h
    rcases h with (h | h) | h
    · exact Or.inl (Or.inl h)
    · exact Or.inr h
    · exact Or.inl (Or.inr h)

def fee (execution data : Nat) := execution + data

theorem feeMonotone (a b c d : Nat) (h : a ≤ c) (i : b ≤ d) :
    fee a b ≤ fee c d := by
  simp [fee]
  omega

def eligible (now deadline : Nat) (valid mature : Prop) : Prop :=
  deadline ≤ now ∧ valid ∧ mature

theorem notBeforeDeadline (now deadline : Nat) (v m : Prop) (early : now < deadline) :
    ¬ eligible now deadline v m := by
  intro h
  have := h.1
  omega

theorem invalidGame (now deadline : Nat) (v m : Prop) (h : ¬ v) :
    ¬ eligible now deadline v m := by
  intro a
  exact h a.2.1

theorem retryBound (n : Nat) (h : n > 0) : n - 1 < n := by omega

theorem invariantTrace {α : Type} (step : α → α) (P : α → Prop)
    (preserve : ∀ s, P s → P (step s)) (start : α) (init : P start) :
    ∀ n : Nat, P (Nat.rec start (fun _ s => step s) n) := by
  intro n
  induction n with
  | zero => exact init
  | succ n ih => exact preserve _ ih

theorem modularAdd (a b modulus : Nat) :
    ((a % modulus) + (b % modulus)) % modulus = (a + b) % modulus := by
  exact (Nat.add_mod a b modulus).symm

#print axioms chainBinding
#print axioms rootBinding
#print axioms versionBinding
#print axioms composePredicate
#print axioms losslessLookup
#print axioms restoreFromExactDelta
#print axioms mismatchRejected
#print axioms migrationSumTwo
#print axioms conservation
#print axioms noNegativeDebit
#print axioms consumedNotFresh
#print axioms consumePreserves
#print axioms consumeIdempotent
#print axioms consumeCommutes
#print axioms feeMonotone
#print axioms notBeforeDeadline
#print axioms invalidGame
#print axioms retryBound
#print axioms invariantTrace
#print axioms modularAdd
end Whitechain
