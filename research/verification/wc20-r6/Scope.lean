import Std
namespace WC6
-- WCQ-351/352/354, charges and reservation use the same unit.
theorem reserve (b a g f : Nat) : a+g+f ≤ b ↔ g+f ≤ b ∧ a ≤ b-(g+f) := by omega
theorem zeroTooMuch (b g f : Nat) (h : b < g+f) : ¬0+g+f ≤ b := by omega
-- WCQ-381/401/403/404. A set of observed heights has already been deduplicated.
theorem count (a b : Nat) (h : a ≤ b) :
    (List.range' a (b+1-a)).length = b-a+1 := by simp; omega
theorem gap (a b k : Nat) (h : a ≤ b) (u : k ≤ b-a+1) :
    k + (b-a+1-k) = b+1-a := by omega
theorem links (a b : Nat) (h : a ≤ b) :
    b-a+1-1 = b-a ∧ a+(b-a)=b := by omega
-- WCQ-411/412 and number of earlier to later pairs.
theorem ordered (n : Nat) : n*(n-1) = n*n-n := by rw [Nat.mul_sub,Nat.mul_one]
theorem panelCounts : 2^4-1=15 ∧ 15*14=210 ∧ 450*449/2=101025 := by decide
-- WCQ-599. Avoid float and rounding errors, percentages use integer cross products.
theorem joint (oldT newT oldM newM : Nat) (h : newM ≤ oldM) :
   (20*newT ≤ oldT ∧ 10*newM ≤ oldM) ↔
   (20*newT ≤ oldT ∧ 90*oldM ≤ 100*(oldM-newM)) := by omega
#print axioms reserve
#print axioms zeroTooMuch
#print axioms count
#print axioms gap
#print axioms links
#print axioms ordered
#print axioms panelCounts
#print axioms joint
end WC6
