import Std
namespace Rounding
theorem firstSecond (e first second : Nat)
    (h₁ : first ≤ 2 * e + 1) (h₂ : second ≤ 3 * first + 2) :
    second ≤ 6 * e + 5 := by omega

theorem integerStep (x y d next : Nat)
    (h : x ≤ y + d) (oneRound : next ≤ 3 * x + 2) :
    next ≤ 3 * y + 3 * d + 2 := by omega

#print axioms firstSecond
#print axioms integerStep
end Rounding
