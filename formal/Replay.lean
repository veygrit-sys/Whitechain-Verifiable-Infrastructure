import Serial
open Retry
def main (args : List String) : IO Unit := do
  let mut t : Table := ⟨10,[]⟩
  for line in (← IO.FS.lines args.head!) do
    if line == "reset" then
      t := ⟨10,[]⟩
    else
      let [k,v,c] := line.splitOn " " | throw (IO.userError "bad row")
      let cut ← match c with
        | "normal" => pure Cut.normal
        | "commit" => pure Cut.afterCommit
        | "record" | "debit" => pure Cut.beforeCommit
        | _ => throw (IO.userError "bad cut")
      let (next,res) := execOne t (n := 1) ⟨0,(k.toNat!,v.toNat!),cut⟩
      t := next
      let label := match res with
        | .accepted => "accepted"
        | .retry => "retry"
        | .insufficient => "insufficient"
        | .conflict => "conflict"
        | .lost => "lost"
      IO.println s!"{label} {t.cash} {(t.rows.lookup 0).getD 0} {(t.rows.lookup 1).getD 0}"
