import Std

/-!
Paper XVIII R03, arithmetic consequences and finite checks.
The hypotheses below are explicit inputs. The development does not assume or
prove an implementation of the Selmer-group comparison or of modular symbols.
-/

namespace PaperXVIII

-- The rank argument after the comparison in the sketch of Theorem 2.1.
theorem rankEquality (m r c : Nat) (pts : m ≤ r) (bound : r + c ≤ m) :
    r = m ∧ c = 0 := by omega

-- Corollary 2.3: once finiteness, the valuation bound, and evenness are supplied.
theorem shortBound (v t : Nat) (even : v = 2 * t) (bound : v ≤ 1) :
    v = 0 := by omega

theorem firstBound (v : Nat) (bound : v ≤ 0) : v = 0 := by omega

private theorem scaleDiv {d x : Int} (c : Int) (h : d ∣ x) : d ∣ c * x := by
  obtain ⟨t, ht⟩ := h
  exact ⟨c * t, by rw [ht, Int.mul_left_comm]⟩

-- Lemma 2.4's first congruence, treated as an input.
theorem firstCongruence (a p x y : Int) (h : p ∣ y - a * x) (hx : x = 0) :
    p ∣ y := by
  simpa [hx] using h

-- Proposition 2.5, zero branch. b k is a chosen representative at layer k+1.
-- The given norm relation has already been reduced modulo p^2.
theorem persistence (a p : Int) (b : Nat → Int)
    (h0 : b 0 = 0) (h1 : b 1 = 0)
    (step : ∀ k : Nat, p * p ∣ b (k+2) - (a * b (k+1) - p * b k)) :
    ∀ k : Nat, p * p ∣ b (k+1) := by
  have pair : ∀ k : Nat, p * p ∣ b k ∧ p * p ∣ b (k+1) := by
    intro k
    induction k with
    | zero =>
      constructor
      · exact ⟨0, by simp [h0]⟩
      · exact ⟨0, by simp [h1]⟩
    | succ k ih =>
      refine ⟨ih.2, ?_⟩
      have scaled : p * p ∣ a * b (k+1) - p * b k :=
        Int.dvd_sub (scaleDiv a ih.2) (scaleDiv p ih.1)
      exact (Int.dvd_iff_dvd_of_dvd_sub (step k)).mpr scaled
  exact fun k => (pair k).2

-- A bound with exponent at least two allows both 0 and 2 as even exponents.
theorem obstruction (u : Nat) (h : 2 ≤ u) :
    ∃ v w : Nat, v ≠ w ∧ v ≤ u ∧ w ≤ u ∧ v % 2 = 0 ∧ w % 2 = 0 := by
  exact ⟨0, 2, by omega⟩

-- Proposition 5.1. Inputs: the low-order implication, parity, and an upper
-- bound from a nonzero derivative. No derivative value is asserted here.
theorem rankThree (rho : Nat) (low : rho ≤ 1 → 3 = rho)
    (parity : rho % 2 = 1) (upper : rho ≤ 3) : rho = 3 := by omega

theorem rankFour (rho : Nat) (low : rho ≤ 1 → 4 = rho)
    (parity : rho % 2 = 0) (upper : rho ≤ 4) : rho = 2 ∨ rho = 4 := by omega

-- Each canonical input is (p, b1, b2, recorded tag). A zero in the second
-- residue column on a first-layer success denotes an unused field.
def verdict (p x y : Nat) : Nat :=
  if p < 5 then 0 else if 97 < p then 0 else if p ≤ x then 0 else
  if x = 0 then
    if p*p ≤ y then 0 else if y % p = 0 then (if y = 0 then 3 else 2) else 0
  else if y = 0 then 1 else 0

abbrev Row := Nat × Nat × Nat × Nat

def accepted (r : Row) : Bool :=
  let (p,x,y,t) := r
  (t != 0) && (verdict p x y == t)

def hasTag (t : Nat) (r : Row) : Bool := r.2.2.2 == t

def batchOK (rs : List Row) (n₁ n₂ n₃ : Nat) : Bool :=
  rs.all accepted &&
  ((rs.filter (hasTag 1)).length == n₁) &&
  ((rs.filter (hasTag 2)).length == n₂) &&
  ((rs.filter (hasTag 3)).length == n₃)

theorem rejectBadRows :
    accepted (7,0,3,2) = false ∧ accepted (5,5,0,1) = false ∧
    accepted (5,0,25,2) = false ∧ accepted (7,0,0,1) = false ∧
    accepted (5,1,5,1) = false ∧ accepted (3,0,0,0) = false := by decide +kernel

#print axioms rankEquality
#print axioms shortBound
#print axioms firstBound
#print axioms firstCongruence
#print axioms persistence
#print axioms obstruction
#print axioms rankThree
#print axioms rankFour
#print axioms rejectBadRows

end PaperXVIII
