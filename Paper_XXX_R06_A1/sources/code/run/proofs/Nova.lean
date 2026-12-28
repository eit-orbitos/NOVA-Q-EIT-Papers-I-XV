import Sphere
import Core
namespace Nova
-- Problem and Layer already have 7 and 6 constructors respectively.
def slots : List Problem := [.bsd,.rh,.ym,.ns,.poincare,.hodge,.complexity]
theorem seven : slots.Nodup ∧ slots.length = 7 := by decide
theorem covered (p : Problem) : p ∈ slots := by cases p <;> decide
theorem shared (p : Problem) :
    layer p = .topology ↔ p = .hodge ∨ p = .poincare := by cases p <;> decide

-- A row carries a source role. An extra row or a duplicate is an invalid certificate.
structure Row where
  role : Problem
  check : Status

def ready (rs : List Row) : Prop :=
  (rs.map Row.role).Nodup ∧ (∀ p, p ∈ rs.map Row.role) ∧
    (∀ r ∈ rs, r.check = .pass)

theorem no_duplicates {rs} (ok : ready rs) : (rs.map Row.role).Nodup := ok.1
theorem blocks {rs} {r : Row} (hr : r ∈ rs) (h : r.check ≠ .pass) :
    ¬ ready rs := fun ok => h (ok.2.2 r hr)

theorem missing {rs : List Row} {p} (h : p ∉ rs.map Row.role) :
    ¬ ready rs := fun ok => h (ok.2.1 p)

-- Observation bins represent sets. A report need not choose a canonical bin.
def Distinct {I : Type} (L U : I → Nat) : Prop :=
  ∀ i j, i ≠ j → U i < L j ∨ U j < L i
def Hits {I : Type} (L U : I → Nat) (i : I) (b : Nat) : Prop :=
  L i ≤ b ∧ b ≤ U i

theorem unique_index {I : Type} {L U : I → Nat} (sep : Distinct L U)
    {b i j} (h : Hits L U i b) (k : Hits L U j b) : i = j := by
  apply Classical.byContradiction
  intro hn
  rcases sep i j hn with p | p
  · exact (Nat.not_lt_of_ge (Nat.le_trans k.1 h.2) p)
  · exact (Nat.not_lt_of_ge (Nat.le_trans h.1 k.2) p)

def code (i : Nat) (b : Bool) := 2*i + (if b then 1 else 0)
theorem recover (i : Nat) (b : Bool) :
    code i b / 2 = i ∧ decide (code i b % 2 = 1) = b := by
  cases b <;> simp [code] <;> omega

theorem below_limit {i : Nat} (hi : i < 9999) (b : Bool) : code i b < 2^15 := by
  cases b <;> simp [code] <;> omega
theorem count_control : 2^14 < 19998 ∧ 19998 ≤ 2^15 := by decide

theorem sign_needed : ¬ ∃ d, Recovers (fun x : Nat × Bool => x.1) Prod.snd d :=
  obstruct (x := (0,false)) (y := (0,true)) rfl (by decide)
theorem loop_requires_injective {A B : Type} (f : A → B) (g : B → A)
    (ret : ∀ x, g (f x) = x) {x y} (e : f x = f y) : x = y :=
  (ret x).symm.trans ((congrArg g e).trans (ret y))
end Nova
#print axioms Nova.blocks
#print axioms Nova.unique_index
#print axioms Nova.recover
#print axioms Nova.sign_needed
