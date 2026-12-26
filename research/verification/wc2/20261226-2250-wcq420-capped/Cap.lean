import Std
theorem capTogether (a b : Nat) :
    min 2 (min 2 a + min 2 b) = min 2 (a+b) := by omega
#print axioms capTogether
