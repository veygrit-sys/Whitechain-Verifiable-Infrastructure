import Std
namespace WC7
theorem q301 : 4+2>5 := by decide
theorem q302 (S T : Nat → Prop) (h : ∀ i, T i → S i) (i : Nat) : (S i ∨ T i) ↔ S i :=
  ⟨fun p => p.elim id (h i), Or.inl⟩
theorem q303 (n k g : Nat) (hk : 0<k) :
    n ≤ g*k ↔ (n+k-1)/k ≤ g := by
  rw [Nat.div_le_iff_le_mul hk]
  omega
theorem q304 : 5*(5-1)=20 := by decide
theorem q306 : ¬ ∃ a : Nat, a ∈ ([] : List Nat) := by simp
theorem q309 : 5*2^4=80 := by decide
theorem q337 : 2^1<3 ∧ 3≤2^2 := by decide
theorem q338 : 3*5=15 := by decide
theorem q346 : 21000*5=105000 := by decide
theorem q347 : max 3 5=5 := by decide
theorem q348 : max 7 5+2=9 := by decide
theorem q349 : 80+15≤100 ∧ 80+15+6>100 := by decide
theorem q351 : 80+15+6>100 := by decide
theorem q353 (e l E L b x : Nat) (he : e≤E) (hl : l≤L) (h : x+E+L≤b) : x+e+l≤b := by omega
theorem q356 : 3+3+4=10 ∧ 4-3=1 ∧
    ∀ a b c : Nat, a≤b → b≤c → a+b+c=10 → 1≤c-a := by refine ⟨by decide, by decide, ?_⟩; intro a b c ab bc s; omega
theorem q357 (n k : Nat) : n-k*(n/k)=n%k := by have := Nat.div_add_mod n k; omega
theorem q358 (n : Nat) : n*4-n*3=n := by omega
theorem q476 : 30*24*3600=2592000 := by decide
theorem q477 : (29*24+23)/(30*24)=0 := by decide
theorem q478 : 90/30=3 := by decide
theorem q479 : (31-29)/30=0 := by decide
theorem q481 : 10*10^18=10000000000000000000 := by decide
theorem q482 : 10*10^18-1<10*10^18 := by decide
theorem q483 : 6+6=12 ∧ 6<10 := by decide
-- Initial principal in hundredths, exact arithmetic at both steps.
theorem q487 : 10000*101%100=0 ∧ 10100*101%100=0 ∧
  10000*101/100*101/100-10000=201 := by decide
theorem q566 : (131072+65535)/65536=2 := by decide
theorem q567 : (131073+65535)/65536=3 := by decide
theorem q568 (n h p : Nat) : n+h ≤ p*65536 ↔ (n+h+65535)/65536 ≤ p := by omega
theorem q571 : 33/16=2 := by decide
theorem q572 : 33%16=1 := by decide
theorem q573 (n : Nat) : 16*(n/16)+n%16=n := Nat.div_add_mod n 16
theorem q574 : (List.range 32).take 16 = (List.range 31 ++ [32]).take 16 ∧
   List.range 32 ≠ List.range 31 ++ [32] := by decide
theorem q576 : [0,1,0].eraseDups.length=2 := by decide
theorem q577 : [0,1,0].map (fun i => [0,1][i]?) = [some 0,some 1,some 0] := by decide
theorem q578 : (none : Option Nat) ≠ some 0 := by decide
theorem q581 : 100-40=60 := by decide
theorem q582 : 40+70>100 := by decide
theorem q586 : (true && false)=false := by decide
theorem q587 (a b t : Nat) : max a b ≤ t ↔ a≤t ∧ b≤t := by omega
theorem q588 (pay expiry t : Nat) (h : expiry≤pay) : ¬(pay≤t ∧ t<expiry) := by omega
theorem q589 (a b i j : Nat) (h : i≠j) : (a,i)≠(b,j) := fun e => h (congrArg Prod.snd e)
theorem q594 (fixed other : Nat) (h : fixed>0) : fixed+other>0 := by omega
theorem q596 (t : Nat) (h : 20≤t) : 5*t≥100 ∧ 5*20=100 := by omega
theorem q597 (p t : Nat) (h : 100≤t+p) (s : 20*t≤100) : 95≤p := by omega
theorem q598 (r : Nat) (h : 12≤r) : ¬(10*r≤100) := by omega
end WC7
#print axioms WC7.q301
#print axioms WC7.q302
#print axioms WC7.q303
#print axioms WC7.q304
#print axioms WC7.q306
#print axioms WC7.q309
#print axioms WC7.q337
#print axioms WC7.q338
#print axioms WC7.q346
#print axioms WC7.q347
#print axioms WC7.q348
#print axioms WC7.q349
#print axioms WC7.q351
#print axioms WC7.q353
#print axioms WC7.q356
#print axioms WC7.q357
#print axioms WC7.q358
#print axioms WC7.q476
#print axioms WC7.q477
#print axioms WC7.q478
#print axioms WC7.q479
#print axioms WC7.q481
#print axioms WC7.q482
#print axioms WC7.q483
#print axioms WC7.q487
#print axioms WC7.q566
#print axioms WC7.q567
#print axioms WC7.q568
#print axioms WC7.q571
#print axioms WC7.q572
#print axioms WC7.q573
#print axioms WC7.q574
#print axioms WC7.q576
#print axioms WC7.q577
#print axioms WC7.q578
#print axioms WC7.q581
#print axioms WC7.q582
#print axioms WC7.q586
#print axioms WC7.q587
#print axioms WC7.q588
#print axioms WC7.q589
#print axioms WC7.q594
#print axioms WC7.q596
#print axioms WC7.q597
#print axioms WC7.q598
