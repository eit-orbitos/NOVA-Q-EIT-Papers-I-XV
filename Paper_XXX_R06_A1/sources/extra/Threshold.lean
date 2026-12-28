import Certificate
import Witness

/- Paper XXX R05. Composition over a supplied reading relation.
   The two hypotheses below are explicit. There is no axiom for the CSV,
   spectral enclosures or a real exponential function. -/
namespace Nova.R05
open Nova.Bins

def decode : List Row → Nat → Nat
  | [], _ => 0
  | r :: rs, z =>
    if r.lo ≤ z ∧ z ≤ r.hi then r.index else decode rs z

theorem decode_eq {xs : List Row} (uniqueRow : UniqueReadings xs)
    (r : Row) (hr : r ∈ xs) (z : Nat) (h : Reads r z) :
    decode xs z = r.index := by
  induction xs with
  | nil => simp at hr
  | cons first rest ih =>
    rw [decode]
    split
    next hit =>
      exact congrArg Row.index (uniqueRow first (by simp) r hr z hit h)
    next miss =>
      have tail : UniqueReadings rest := by
        intro u hu v hv t hu' hv'
        exact uniqueRow u (List.mem_cons_of_mem first hu) v
          (List.mem_cons_of_mem first hv) t hu' hv'
      rcases List.mem_cons.mp hr with same | inside
      · subst r
        exact False.elim (miss h)
      · exact ih tail inside

abbrev Relation := Nat → Nat → Nat → Prop
def Decodable (F : Relation) (q : Nat) : Prop :=
  ∃ D : Nat → Nat, ∀ i z, F q i z → D z = i

/-- F q i z means that index i can give the integer z at precision q.
    No monotonicity across different q is assumed. -/
theorem first42 (F : Relation)
    (four : ∀ q, q < 42 → ∀ s ∈ [a,b,c,d], F q s.index (bin s.floor57 q))
    (covered : ∀ i z, F 42 i z → ∃ r ∈ table42, r.index = i ∧ Reads r z) :
    Decodable F 42 ∧ ∀ q, q < 42 → ¬ Decodable F q := by
  constructor
  · refine ⟨decode table42, ?_⟩
    intro i z h
    obtain ⟨r,hr,hi,hz⟩ := covered i z h
    exact (decode_eq certificate42.2.2.2 r hr z hz).trans hi
  · intro q hq possible
    obtain ⟨D,hD⟩ := possible
    have agrees : ∀ s ∈ [a,b,c,d], decodes D q s := by
      intro s hs
      exact hD _ _ (four q hq s hs)
    exact noDecoder hq D ⟨agrees a (by simp), agrees b (by simp),
      agrees c (by simp), agrees d (by simp)⟩
end Nova.R05
#print axioms Nova.R05.decode_eq
#print axioms Nova.R05.first42
