/-
Paper XVIII R04, Proposition 2.5(ii) as corrected in R04, valuation layer only.
Notation: s = v_p(#Sha(E)[p^∞]); v = v_p(b_n) at a layer n with b_n ≠ 0.
Inputs taken from the paper, not proved here: Theorem 2.1 (finiteness and s ≤ v when b_n ≠ 0),
the Cassels–Tate pairing (s even) and Lemma 2.4 (v_p(b_n) ≥ 2 for n ≥ 2 when b_1 = b_2 = 0).
-/
namespace PaperXVIIIFix

/-- A layer with exponent v gives the order bound p²: every even s ≤ v is 0 or 2. -/
def GivesPSquared (v : Nat) : Prop :=
  ∀ s : Nat, s ≤ v → s % 2 = 0 → s = 0 ∨ s = 2

-- The R03 wording "every exponent is at least 2, hence the order is 1 or p²" does not follow:
-- an exponent of 4 allows the even value s = 4.
theorem old_claim_fails : ¬ (∀ v : Nat, 2 ≤ v → GivesPSquared v) := by
  intro h
  have := h 4 (by decide) 4 (Nat.le_refl 4) rfl
  omega

-- Every applicable layer has exponent at least 2, so no layer gives s ≤ 1:
-- the method never proves Sha[p^∞] = 0.
theorem never_certifies (w : Nat → Nat) (hw : ∀ n, 2 ≤ n → 2 ≤ w n) :
    ¬ ∃ n, 2 ≤ n ∧ w n ≤ 1 := by
  rintro ⟨n, hn, h⟩
  have := hw n hn
  omega

-- An exponent v gives the bound p² exactly when v ≤ 3.
theorem p_squared_iff (v : Nat) : GivesPSquared v ↔ v ≤ 3 := by
  constructor
  · intro h
    cases Nat.lt_or_ge v 4 with
    | inl hlt => omega
    | inr hge =>
      have := h 4 hge rfl
      omega
  · intro hv s hs he
    omega

-- In case (ii), Lemma 2.4 gives v ≥ 2, so the bound p² comes exactly from v = 2 or v = 3.
theorem case_ii (v : Nat) (h : 2 ≤ v) : GivesPSquared v ↔ v = 2 ∨ v = 3 := by
  rw [p_squared_iff]
  constructor
  · intro hv
    omega
  · intro hv
    omega

-- The bound never excludes s = 2 when v ≥ 2, so no layer proves vanishing.
theorem two_not_excluded (v : Nat) (h : 2 ≤ v) : 2 ≤ v ∧ 2 % 2 = 0 ∧ 2 ≠ 0 := by
  omega

end PaperXVIIIFix

#print axioms PaperXVIIIFix.old_claim_fails
#print axioms PaperXVIIIFix.never_certifies
#print axioms PaperXVIIIFix.p_squared_iff
#print axioms PaperXVIIIFix.case_ii
#print axioms PaperXVIIIFix.two_not_excluded
