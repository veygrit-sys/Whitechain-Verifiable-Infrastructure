import Delta
open WC4
def main : IO Unit := do
 for n in [0:65536] do
  let old : Fin 16 → Option Nat := fun i => some (i.val+1)
  let mask : Fin 16 → Bool := fun i => n.testBit i.val
  let live : Fin 16 → Bool := fun i => (i.val % 2 == 1)
  let value : Fin 16 → Nat := fun i => 33+i.val
  let b := branch old mask live value
  let mut buf := ByteArray.empty
  for i in [0:16] do
    buf := buf.push (UInt8.ofNat ((b ⟨i%16, by omega⟩).getD 0))
  (← IO.getStdout).write buf
