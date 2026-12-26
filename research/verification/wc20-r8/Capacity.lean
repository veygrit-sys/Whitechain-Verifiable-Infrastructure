import Std
namespace WC8
abbrev Address := Fin (2^160)
theorem size : (2:Nat)^160 = 1461501637330902918203684832716283019655932542976 := by decide
theorem byteCount : (256:Nat)^20 = 2^160 := by decide
theorem last : (2:Nat)^160-1 < 2^160 := by decide
theorem route (x : Address) (w : Nat) (hw : 0<w) :
 x.val%w<w ∧ w*(x.val/w)+x.val%w=x.val :=
 ⟨Nat.mod_lt _ hw,Nat.div_add_mod _ _⟩
theorem split (x a w : Nat) :
 (a≤x ∧ x<a+2*w) ↔ ((a≤x ∧ x<a+w) ∨ (a+w≤x ∧ x<a+2*w)) := by omega
theorem disjoint (x a w : Nat) (h : x<a+w) : ¬ a+w≤x := by omega
theorem panels (n p : Nat) : n≤64*p ↔ (n+63)/64≤p := by omega
theorem resume (n s i : Nat) (h : s≤n) :
 (i<n ↔ i<s ∨ (s≤i ∧ i<n)) := by omega
theorem overlay (base delta : Address → Prop) (x : Address) :
 (base x ∨ delta x) ↔ (base x ∨ (delta x ∧ ¬base x)) := by
 by_cases h : base x <;> simp [h]
theorem separate (base delta : Address → Prop) (x : Address)
 (h : delta x ∧ ¬base x) : ¬base x := h.2
theorem sparse (n : Nat) (hn : 0<n) : (n+63)/64≤n := by omega
theorem tenM : (10000000+63)/64=156250 := by decide
theorem hundredM : (100000000+63)/64=1562500 := by decide
end WC8
#print axioms WC8.size
#print axioms WC8.byteCount
#print axioms WC8.last
#print axioms WC8.route
#print axioms WC8.split
#print axioms WC8.disjoint
#print axioms WC8.panels
#print axioms WC8.resume
#print axioms WC8.overlay
#print axioms WC8.separate
#print axioms WC8.sparse
#print axioms WC8.tenM
#print axioms WC8.hundredM
