import Rules
open WC2
def main : IO Unit := do
 for v in [false,true] do
  for m in [false,true] do
   for r in [false,true] do
    for i in [:8] do
     for j in [:8] do
      for k in [:8] do
       let s := soul v m r
       let z := reconcile i [j,k]
       IO.println s!"{s} {afford i j k 2 1} {behind i j} {z.1} {z.2} {ship s m v i j k 4}"
