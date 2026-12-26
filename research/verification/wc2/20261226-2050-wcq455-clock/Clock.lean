import Std

theorem robustWindow (lo hi radius beginAt duration : Int) (hr : 0 ≤ radius) :
    (∀ shift : Int, -radius ≤ shift → shift ≤ radius →
      lo + shift ≤ beginAt ∧ beginAt + duration ≤ hi + shift) ↔
    lo + radius ≤ beginAt ∧ beginAt + duration ≤ hi - radius := by
  constructor
  · intro h
    have hl := h radius (by omega) (by omega)
    have hu := h (-radius) (by omega) (by omega)
    omega
  · intro h shift hs ht
    omega

#print axioms robustWindow
