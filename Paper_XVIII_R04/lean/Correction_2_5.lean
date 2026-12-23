/-
Paper XVIII R03, Proposition 2.5(ii): corrected statement, valuation layer only.
Notation: s = v_p(#Sha(E)[p^∞]); w n = v_p(b_n) when b_n ≠ 0.
Inputs taken from the paper, not proved here: Theorem 2.1 (s ≤ w n when b_n ≠ 0),
the Cassels–Tate pairing (s even) and Lemma 2.4 (w n ≥ 2 for n ≥ 2 when b_1 = b_2 = 0).
-/
namespace PaperXVIIIFix

-- The old wording "bound ≥ p², hence #Sha ∈ {1, p²}" does not follow:
-- an exponent bound u = 4 is compatible with the even value s = 4.
theorem old_claim_fails :
    ¬ (∀ s u : Nat, 2 ≤ u → s ≤ u → s % 2 = 0 → s = 0 ∨ s = 2) := by
  intro h
  have := h 4 4 (by decide) (Nat.le_refl 4) rfl
  omega

-- Corrected (ii), first part: every applicable layer has exponent ≥ 2,
-- so no layer yields the certificate condition s ≤ 1.
theorem never_certifies (w : Nat → Nat) (hw : ∀ n, 2 ≤ n → 2 ≤ w n) :
    ¬ ∃ n, 2 ≤ n ∧ w n ≤ 1 := by
  rintro ⟨n, hn, h⟩
  have := hw n hn
  omega

-- Corrected (ii), second part: only a layer with exponent exactly 2 gives {1, p²}.
theorem exact_two (s : Nat) (bound : s ≤ 2) (even : s % 2 = 0) :
    s = 0 ∨ s = 2 := by
  omega

-- The bound alone never excludes s = 2, so the method cannot prove Sha[p^∞] = 0.
theorem two_not_excluded (u : Nat) (h : 2 ≤ u) : 2 ≤ u ∧ 2 % 2 = 0 ∧ 2 ≠ 0 := by
  omega

end PaperXVIIIFix

#print axioms PaperXVIIIFix.old_claim_fails
#print axioms PaperXVIIIFix.never_certifies
#print axioms PaperXVIIIFix.exact_two
#print axioms PaperXVIIIFix.two_not_excluded
