import Std
namespace Matching
theorem scaledSum (d x y : Nat) : d*x + d*y = d*(x+y) :=
  (Nat.mul_add d x y).symm

theorem scaledEqualIff (d x y : Nat) (positive : 0 < d) :
    d*x = d*y ↔ x=y := by
  constructor
  · exact Nat.eq_of_mul_eq_mul_left positive
  · intro h
    rw [h]
#print axioms scaledSum
#print axioms scaledEqualIff
end Matching
