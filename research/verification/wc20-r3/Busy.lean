import Transfer
open Retry WC3
def main (args : List String) : IO Unit := do
  let mut t : Table := ⟨10,[]⟩
  for line in (← IO.FS.lines args.head!) do
    if line == "reset" then
      t := ⟨10,[]⟩
    else
      let [k,v,c] := line.splitOn " " | throw (IO.userError "bad row")
      let e : Option (Event 1) ← match c with
        | "busy" => pure none
        | "normal" => pure (some ⟨(0 : Fin 1),(k.toNat!,v.toNat!),.normal⟩)
        | "commit" => pure (some ⟨(0 : Fin 1),(k.toNat!,v.toNat!),.afterCommit⟩)
        | "record" | "debit" => pure (some ⟨(0 : Fin 1),(k.toNat!,v.toNat!),.beforeCommit⟩)
        | _ => throw (IO.userError "bad cut")
      let (next,res) := busy execOne t [e]
      t := next
      let label := match res with
        | [some .accepted] => "accepted"
        | [some .retry] => "retry"
        | [some .conflict] => "conflict"
        | [some .insufficient] => "insufficient"
        | [some .lost] => "lost"
        | [none] => "busy"
        | _ => "invalid"
      IO.println s!"{label} {t.cash} {(t.rows.lookup 0).getD 0} {(t.rows.lookup 1).getD 0}"
