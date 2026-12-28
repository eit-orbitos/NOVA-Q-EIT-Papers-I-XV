import Std
namespace AuditR02
def addr (x y z : Nat) := x+8*y+64*z
theorem address_injective (x y z a b c : Nat)
    (hx : x<8) (hy : y<8) (ha : a<8) (hb : b<8)
    (h : addr x y z = addr a b c) : x=a ∧ y=b ∧ z=c := by
  unfold addr at h
  omega

theorem address_roundtrip (x y z : Nat) (hx : x<8) (hy : y<8) :
    addr x y z % 8 = x ∧ (addr x y z / 8) % 8 = y ∧ addr x y z / 64 = z := by
  unfold addr
  omega

theorem address_bound (x y z d : Nat) (hx : x<8) (hy : y<8) (hz : z<d) :
    addr x y z < 64*d := by
  unfold addr
  omega

structure Profile where
  runId : Nat
  sourceId : Nat
  statementId : Nat
  inId : Nat
  outId : Nat
  deriving DecidableEq

def admitted (approved candidate : Profile) (linked : Bool) : Prop :=
  candidate = approved ∧ linked = true

theorem rebind_source_rejected (p q : Profile) (linked : Bool)
    (h : q.sourceId ≠ p.sourceId) : ¬ admitted p q linked := by
  intro ha
  exact h (congrArg Profile.sourceId ha.1)

theorem rebind_statement_rejected (p q : Profile) (linked : Bool)
    (h : q.statementId ≠ p.statementId) : ¬ admitted p q linked := by
  intro ha
  exact h (congrArg Profile.statementId ha.1)

theorem rebind_run_rejected (p q : Profile) (linked : Bool)
    (h : q.runId ≠ p.runId) : ¬ admitted p q linked := by
  intro ha
  exact h (congrArg Profile.runId ha.1)

theorem wrong_edge_rejected (p q : Profile) (linked : Bool)
    (h : q.inId ≠ p.inId ∨ q.outId ≠ p.outId) : ¬ admitted p q linked := by
  intro ha
  rcases h with h | h
  · exact h (congrArg Profile.inId ha.1)
  · exact h (congrArg Profile.outId ha.1)

def allReceipts (rs : Fin 21 → Option Bool) : Prop := ∀ i, rs i = some true
theorem missing_slot_rejected (rs : Fin 21 → Option Bool) (i : Fin 21)
    (h : rs i = none) : ¬ allReceipts rs := by
  intro ha
  have hi := ha i
  rw [h] at hi
  contradiction

theorem failed_slot_rejected (rs : Fin 21 → Option Bool) (i : Fin 21)
    (h : rs i = some false) : ¬ allReceipts rs := by
  intro ha
  have hi := ha i
  rw [h] at hi
  contradiction

theorem preserved_query {A B C : Type} (encode : A → B) (decode : B → A)
    (q : A → C) (left : ∀ a, decode (encode a) = a) (a : A) :
    q (decode (encode a)) = q a := congrArg q (left a)

#print axioms address_injective
#print axioms address_roundtrip
#print axioms address_bound
#print axioms rebind_source_rejected
#print axioms rebind_statement_rejected
#print axioms rebind_run_rejected
#print axioms wrong_edge_rejected
#print axioms missing_slot_rejected
#print axioms failed_slot_rejected
#print axioms preserved_query
end AuditR02
