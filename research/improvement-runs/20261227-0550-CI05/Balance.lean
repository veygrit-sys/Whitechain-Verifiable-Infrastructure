import Std
namespace Balance
theorem earliestDebit (cash first credit last : Nat) :
    (first ≤ cash ∧ last ≤ cash - first + credit) ↔
    (first ≤ cash ∧ first + last ≤ cash + credit) := by omega
#print axioms earliestDebit
end Balance
