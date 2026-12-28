import Temporal

/- Paper XXX, R03, §§12.3–12.4. The grid index is zero-based. This file
   extends the linked integer model in Temporal.lean. All arithmetic below
   is exact. A reading is the integer grid position, before division by 2^k. -/
namespace Nova.Temporal.Quantized

def den : Nat := 19997 * denominator

/-- Nearest rounding, with ties upward. The division is natural-number floor. -/
def readout (k c : Nat) : Nat :=
  (2 * (codeNum c * 2^k) + den) / (2 * den)

/-- Closed half-cell criterion, allowing either answer at an exact tie. -/
def Near (k c q : Nat) : Prop :=
  q * (2 * den) ≤ 2 * (codeNum c * 2^k) + den ∧
  2 * (codeNum c * 2^k) ≤ q * (2 * den) + den

theorem readout_near (k c : Nat) : Near k c (readout k c) := by
  let n := 2 * (codeNum c * 2^k) + den
  have h : n < n / (2 * den) * (2 * den) + 2 * den :=
    Nat.lt_div_mul_add (by decide)
  refine ⟨Nat.div_mul_le_self n (2 * den), ?_⟩
  unfold readout
  dsimp only [n] at h
  omega

/-- A strict ordering of all nearest readings. This also applies if the
    convention for exact ties changes from one input to the next. -/
theorem near_strict {k a b qa qb : Nat} (hk : 15 ≤ k)
    (lt : a < b) (hb : b ≤ 19997) (haq : Near k a qa) (hbq : Near k b qb) :
    qa < qb := by
  have hgap := Nat.mul_le_mul_right (2^k) (all_gaps lt hb)
  rw [Nat.add_mul] at hgap
  have hscale : den < 169967 * 2^k := by
    have h : den < 169967 * 2^15 := by
      change 19997 * 199960 < 169967 * 32768
      rw [Nat.mul_comm 19997 199960]
      exact cleared_gap
    exact Nat.lt_of_lt_of_le h (Nat.mul_le_mul_left _ (Nat.pow_le_pow_right (by decide) hk))
  have h1 := haq.1
  have h2 := hbq.2
  apply Nat.lt_of_mul_lt_mul_right (a := 2 * den)
  omega

theorem readout_injective {k a b : Nat} (hk : 15 ≤ k)
    (ha : a ≤ 19997) (hb : b ≤ 19997) (same : readout k a = readout k b) :
    a = b := by
  rcases Nat.lt_trichotomy a b with lt | eq | gt
  · exact False.elim ((Nat.ne_of_lt (near_strict hk lt hb
      (readout_near k a) (readout_near k b))) same)
  · exact eq
  · exact False.elim ((Nat.ne_of_lt (near_strict hk gt ha
      (readout_near k b) (readout_near k a))) same.symm)

/-- At 14 fractional bits, the two signs for row 1 merge. -/
theorem collision14 : readout 14 2 = 2 ∧ readout 14 3 = 2 := by decide

/-- At all lower precisions, row 0 already supplies a collision. -/
theorem collision_le13 {k : Nat} (hk : k ≤ 13) :
    readout k 0 = 0 ∧ readout k 1 = 0 := by
  have hp : 2^k ≤ (8192 : Nat) := Nat.pow_le_pow_right (by decide) hk
  have h0 : codeNum 0 = 0 := by decide
  have h1 : codeNum 1 = 199960 := by decide
  unfold readout den denominator
  rw [h0, h1]
  omega

theorem exact_threshold (k : Nat) :
    (∀ a b : Nat, a ≤ 19997 → b ≤ 19997 → readout k a = readout k b → a = b) ↔
    15 ≤ k := by
  constructor
  · intro inj
    by_cases small : k ≤ 13
    · obtain ⟨x, y⟩ := collision_le13 small
      have := inj 0 1 (by decide) (by decide) (x.trans y.symm)
      omega
    by_cases at14 : k = 14
    · subst k
      obtain ⟨x, y⟩ := collision14
      have := inj 2 3 (by decide) (by decide) (x.trans y.symm)
      omega
    omega
  · intro hk _ _ ha hb same
    exact readout_injective hk ha hb same

/-- Finite reference decoder. Look up the input among the first n labels.
    The output is absent if no label has this reading. -/
def lookup (k q : Nat) : Nat → Option Nat
  | 0 => none
  | n+1 => if readout k n = q then some n else lookup k q n

theorem lookup_spec {k q n c : Nat} (hk : 15 ≤ k) (hn : n ≤ 19998) :
    lookup k q n = some c ↔ c < n ∧ readout k c = q := by
  induction n with
  | zero => simp [lookup]
  | succ n ih =>
    rw [lookup]
    split
    next hit =>
      constructor
      · intro eq
        have h : n = c := Option.some.inj eq
        subst c
        exact ⟨Nat.lt_succ_self n, hit⟩
      · rintro ⟨h, eq⟩
        have same := readout_injective hk (a := n) (b := c)
          (by omega) (by omega) (hit.trans eq.symm)
        exact congrArg some same
    next miss =>
      rw [ih (by omega)]
      constructor
      · rintro ⟨h, eq⟩
        exact ⟨by omega, eq⟩
      · rintro ⟨h, eq⟩
        have ne : c ≠ n := by
          intro same
          subst c
          exact miss eq
        exact ⟨by omega, eq⟩

def decode (k q : Nat) : Option (Nat × Nat) :=
  (lookup k q 19998).map fun c => (c / 2, c % 2)

/-- The actual inverse, returning both the row and the sign bit. -/
theorem roundtrip {k i b : Nat} (hk : 15 ≤ k) (hi : i ≤ 9998) (hb : b ≤ 1) :
    decode k (readout k (2*i+b)) = some (i,b) := by
  have ok : lookup k (readout k (2*i+b)) 19998 = some (2*i+b) :=
    (lookup_spec hk (by decide)).2 ⟨by omega, rfl⟩
  unfold decode
  rw [ok]
  change some ((2*i+b)/2, (2*i+b)%2) = some (i,b)
  rw [show (2*i+b)/2 = i by omega, show (2*i+b)%2 = b by omega]

end Nova.Temporal.Quantized

#print axioms Nova.Temporal.Quantized.readout_near
#print axioms Nova.Temporal.Quantized.near_strict
#print axioms Nova.Temporal.Quantized.readout_injective
#print axioms Nova.Temporal.Quantized.collision14
#print axioms Nova.Temporal.Quantized.collision_le13
#print axioms Nova.Temporal.Quantized.exact_threshold
#print axioms Nova.Temporal.Quantized.lookup_spec
#print axioms Nova.Temporal.Quantized.roundtrip
