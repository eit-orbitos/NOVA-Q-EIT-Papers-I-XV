import Std

/- PRIVATE RESEARCH CANDIDATE — PUBLICATION HOLD. Article 6C unchanged.
   Symbolic transcription of the EIT/TIE V1.3 panel §16.3 with a separate
   branch for V1.2 §§1–5. The scalar operations are supplied by the caller.
   See README.md for the precise scope of the exact integer theorems. -/
namespace Nova.Temporal

/-- Input fields with separate previous and current memory. -/
structure Frame (K : Type) where
  deltaE : K
  information : K
  theta : K
  lambda : K
  prev : K
  current : K
  activity : K
  dR : K
  alpha : K
  beta : K
  delta : K
  sn : K

section Formulas

variable {K : Type}

def tEIT [Mul K] (deltaE information theta lam : K) : K :=
  deltaE * information * theta * lam

def kTIE [Mul K] (pi phi : K) : K := pi * phi

def dEIT [Mul K] (dR pi phi : K) : K := dR * kTIE pi phi

def eta [Mul K] [Neg K] (exponential : K → K) (alpha sn : K) : K :=
  exponential ((-alpha) * sn)

def past [Mul K] (x : Frame K) : K := x.prev * x.theta

def present [Mul K] [Neg K] (exponential : K → K) (x : Frame K) : K :=
  x.activity * x.dR * x.theta * x.lambda * eta exponential x.alpha x.sn

def future [Mul K] [Add K] [Neg K] (exponential : K → K) (x : Frame K) : K :=
  (x.prev + x.activity) * x.dR * x.lambda * eta exponential x.alpha x.sn

def total [Mul K] [Add K] [Neg K] (exponential : K → K) (x : Frame K) : K :=
  past x + present exponential x + future exponential x

def memory [Mul K] [Sub K] [OfNat K 1] (m beta sn : K) : K :=
  m * (1 - beta * sn)

def entropyRaw [Mul K] [Add K] (sn delta tPresent : K) : K :=
  sn + delta * tPresent

def entropyClipped [Mul K] [Add K] [Min K] [OfNat K 1] (sn delta tPresent : K) : K :=
  min 1 (entropyRaw sn delta tPresent)

/-- V1.3 §16.3 uses current memory M(t) and the unsaturated sum. -/
def next13 [Mul K] [Add K] [Sub K] [Neg K] [OfNat K 1]
    (exponential : K → K) (x : Frame K) : K × K :=
  (memory x.current x.beta x.sn, entropyRaw x.sn x.delta (present exponential x))

/-- V1.2 §5 uses M(t−1) and caps the sum at one. -/
def next12 [Mul K] [Add K] [Sub K] [Neg K] [OfNat K 1] [Min K]
    (exponential : K → K) (x : Frame K) : K × K :=
  (memory x.prev x.beta x.sn, entropyClipped x.sn x.delta (present exponential x))

/-- Equal memory inputs and an inactive cap imply equal one-step outputs.
    The cap premise explicitly describes the required behavior of min. -/
theorem branches_agree [Mul K] [Add K] [Sub K] [Neg K] [OfNat K 1] [Min K]
    (exponential : K → K) (x : Frame K)
    (same : x.prev = x.current)
    (inactive : min 1 (next13 exponential x).2 = (next13 exponential x).2) :
    next12 exponential x = next13 exponential x := by
  apply Prod.ext
  · change memory x.prev _ _ = memory x.current _ _
    rw [same]
  · exact inactive

end Formulas

/-- Holding the final two factors fixed preserves the ambiguity of a
    product. The example uses only positive integers. -/
theorem exchange (a b theta lam : Nat) :
    tEIT a b theta lam = tEIT b a theta lam := by
  unfold tEIT
  rw [Nat.mul_comm a b]

theorem no_factor_decoder
    (decoder : Nat → Nat × Nat)
    (ok : ∀ a b : Nat, 0 < a → 0 < b → decoder (tEIT a b 1 1) = (a,b)) :
    False := by
  have h := ok 1 2 (by decide) (by decide)
  rw [exchange 1 2 1 1, ok 2 1 (by decide) (by decide)] at h
  contradiction

/-- For SN=i/9998 and beta=1/20 the rational result has this fixed
    positive denominator. No rounding or integer division occurs in num. -/
def denominator : Nat := 20 * 9998
def factor (i : Nat) : Nat := denominator - i
def num (i m : Nat) : Nat := m * factor i

theorem factor_bounds {i : Nat} (hi : i ≤ 9998) :
    19 * 9998 ≤ factor i ∧ factor i ≤ 20 * 9998 := by
  unfold factor denominator
  omega

theorem factor_pos {i : Nat} (hi : i ≤ 9998) : 0 < factor i :=
  Nat.lt_of_lt_of_le (by decide) (factor_bounds hi).1

theorem memory_bounds (m : Nat) {i : Nat} (hi : i ≤ 9998) :
    m * (19 * 9998) ≤ num i m ∧ num i m ≤ m * (20 * 9998) :=
  ⟨Nat.mul_le_mul_left m (factor_bounds hi).1, Nat.mul_le_mul_left m (factor_bounds hi).2⟩

theorem exact_accounting (m : Nat) {i : Nat} (hi : i ≤ 9998) :
    num i m + m * i = m * denominator := by
  unfold num factor
  rw [← Nat.mul_add, Nat.sub_add_cancel (show i ≤ denominator by unfold denominator; omega)]

theorem recover (m : Nat) {i : Nat} (hi : i ≤ 9998) :
    num i m / factor i = m := Nat.mul_div_left m (factor_pos hi)

theorem fixed_index_injective {i m n : Nat} (hi : i ≤ 9998) (he : num i m = num i n) :
    m = n := by
  have h := congrArg (fun x => x / factor i) he
  simpa only [recover m hi, recover n hi] using h

theorem hidden_index_collision :
    num 0 19 = num 9998 20 ∧ (19 : Nat) ≠ 20 := by decide

/-- V1.2 entropy in hundredths, with delta=1/100 and integer T_PRESENT.
    s is the numerator of SN=s/100. -/
def raw100 (s p : Nat) : Nat := s + p
def clipped100 (s p : Nat) : Nat := min 100 (raw100 s p)

theorem saturated {s p : Nat} (h : 100 ≤ s + p) : clipped100 s p = 100 :=
  Nat.min_eq_left h

theorem unsaturated {s p : Nat} (h : s + p ≤ 100) : clipped100 s p = raw100 s p :=
  Nat.min_eq_right h

theorem saturation_collision :
    clipped100 99 1 = clipped100 99 2 ∧ raw100 99 1 ≠ raw100 99 2 := by decide

theorem remember_excess (s p : Nat) :
    clipped100 s p + (raw100 s p - 100) = raw100 s p := by
  unfold clipped100
  omega

/-- Ordered codebook with words 2*i and 2*i+1 on row i.
    All gaps refer to the unrounded integer numerator. -/
def wordNum (i b : Nat) : Nat := num i (2*i + b)

theorem within_gap {i : Nat} (hi : i ≤ 9998) :
    wordNum i 0 + 169967 ≤ wordNum i 1 := by
  simp only [wordNum, num, Nat.add_zero, Nat.add_mul, Nat.one_mul]
  have hf := factor_bounds hi
  omega

theorem crossing_identity {i : Nat} (hi : i ≤ 9997) :
    wordNum (i+1) 0 + 3*i + 2 = wordNum i 1 + denominator := by
  have h0 := exact_accounting (2*i+1) (show i ≤ 9998 by omega)
  have h1 := exact_accounting (2*(i+1)) (show i+1 ≤ 9998 by omega)
  simp only [wordNum, Nat.add_zero]
  simp only [Nat.mul_add, Nat.add_mul, Nat.mul_one, Nat.one_mul, denominator] at h0 h1 ⊢
  omega

theorem crossing_gap {i : Nat} (hi : i ≤ 9997) :
    wordNum i 1 + 169967 ≤ wordNum (i+1) 0 := by
  have h := crossing_identity hi
  unfold denominator at h
  omega

theorem crossing_minimum :
    wordNum 9997 1 + 169967 = wordNum 9998 0 := by decide

theorem cleared_gap : 169967 * 32768 > 199960 * 19997 := by decide

def codeNum (c : Nat) : Nat := num (c / 2) c

theorem adjacent {c : Nat} (hi : c < 19997) :
    codeNum c + 169967 ≤ codeNum (c+1) := by
  unfold codeNum
  rcases Nat.mod_two_eq_zero_or_one c with he | ho
  · have h := within_gap (show c / 2 ≤ 9998 by omega)
    unfold wordNum at h
    rw [show 2*(c/2)+0 = c by omega, show 2*(c/2)+1 = c+1 by omega] at h
    rw [show (c+1)/2 = c/2 by omega]
    exact h
  · have h := crossing_gap (show c / 2 ≤ 9997 by omega)
    unfold wordNum at h
    rw [show 2*(c/2)+1 = c by omega, show 2*(c/2+1)+0 = c+1 by omega] at h
    rw [show (c+1)/2 = c/2+1 by omega]
    exact h

theorem all_gaps {a b : Nat} (lt : a < b) (hi : b ≤ 19997) :
    codeNum a + 169967 ≤ codeNum b := by
  induction b with
  | zero => omega
  | succ b ih =>
    by_cases h : a = b
    · subst b
      exact adjacent (by omega)
    · have older := ih (by omega) (by omega)
      have newer := adjacent (show b < 19997 by omega)
      omega

theorem code_injective {a b : Nat} (ha : a ≤ 19997) (hb : b ≤ 19997)
    (same : codeNum a = codeNum b) : a = b := by
  by_cases h : a < b
  · have hh := all_gaps h hb
    omega
  by_cases g : b < a
  · have gg := all_gaps g ha
    omega
  omega

end Nova.Temporal

#print axioms Nova.Temporal.branches_agree
#print axioms Nova.Temporal.no_factor_decoder
#print axioms Nova.Temporal.fixed_index_injective
#print axioms Nova.Temporal.hidden_index_collision
#print axioms Nova.Temporal.saturation_collision
#print axioms Nova.Temporal.remember_excess
#print axioms Nova.Temporal.within_gap
#print axioms Nova.Temporal.crossing_gap
#print axioms Nova.Temporal.crossing_minimum
#print axioms Nova.Temporal.cleared_gap
#print axioms Nova.Temporal.all_gaps
#print axioms Nova.Temporal.code_injective
