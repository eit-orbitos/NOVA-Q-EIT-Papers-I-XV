import Std
namespace ProofMemory
abbrev Byte := BitVec 8
abbrev Triple := Byte × Byte × Byte
def forward : Triple → Triple
  | (x,y,z) => let a := x + y*y; let b := y + z*z; (a,b,z+a*a)
def inverse : Triple → Triple
  | (a,b,c) => let z := c-a*a; let y := b-z*z; (a-y*y,y,z)
theorem inverse_forward (v : Triple) : inverse (forward v) = v := by
  rcases v with ⟨x,y,z⟩
  simp [forward,inverse,BitVec.add_sub_cancel,BitVec.sub_add_cancel]
theorem forward_inverse (v : Triple) : forward (inverse v) = v := by
  rcases v with ⟨a,b,c⟩
  simp [forward,inverse,BitVec.add_sub_cancel,BitVec.sub_add_cancel]
theorem forward_injective {a b : Triple} (h : forward a = forward b) : a = b := by
  have h' := congrArg inverse h
  simpa only [inverse_forward] using h'

inductive Role where | bsd | rh | ym | ns | topology | hodge | witness
  deriving DecidableEq, Repr
inductive Kind where | proof | enclosure | replay
  deriving DecidableEq, Repr
inductive Status where | passed | failed | unknown
  deriving DecidableEq, Repr
structure Claim where
  role : Role
  runId : Nat
  sourceId : Nat
  inputId : Nat
  outputId : Nat
  statementId : Nat
  deriving DecidableEq, Repr
structure Receipt where
  claim : Claim
  kind : Kind
  artifact : Nat
  status : Status
  deriving DecidableEq, Repr
def valid (c : Claim) (k : Kind) (r : Receipt) : Prop :=
  r.claim = c ∧ r.kind = k ∧ r.artifact ≠ 0 ∧ r.status = .passed
instance (c : Claim) (k : Kind) (r : Receipt) : Decidable (valid c k r) :=
  inferInstanceAs (Decidable (_ ∧ _ ∧ _ ∧ _))
def rolePass (c : Claim) (proof enclosure replay : Option Receipt) : Prop :=
  ∃ p e r, proof = some p ∧ enclosure = some e ∧ replay = some r ∧
    valid c .proof p ∧ valid c .enclosure e ∧ valid c .replay r
theorem missing_proof (c : Claim) (e r : Option Receipt) : ¬ rolePass c none e r := by
  rintro ⟨p, _, _, h, _, _, _, _, _⟩
  contradiction
theorem rolePass_binds (c : Claim) (p e r : Receipt)
    (h : rolePass c (some p) (some e) (some r)) :
    p.claim = c ∧ e.claim = c ∧ r.claim = c := by
  rcases h with ⟨p',e',r',hp,he,hr,hvp,hve,hvr⟩
  cases hp; cases he; cases hr
  exact ⟨hvp.1,hve.1,hvr.1⟩
theorem unknown_rejected (c : Claim) (k : Kind) (r : Receipt)
    (h : r.status = .unknown) : ¬ valid c k r := by
  intro hv
  have hh := hv.2.2.2
  rw [h] at hh
  contradiction
theorem wrong_claim_rejected (c : Claim) (k : Kind) (r : Receipt)
    (h : r.claim ≠ c) : ¬ valid c k r := fun hv => h hv.1
theorem zero_artifact_rejected (c : Claim) (k : Kind) (r : Receipt)
    (h : r.artifact = 0) : ¬ valid c k r := fun hv => hv.2.2.1 h

-- A proof about a connected chain must be supplied separately from receipt acceptance.
def run {S : Type} (step : S → S) : Nat → S → S
  | 0, s => s
  | n+1, s => run step n (step s)
theorem invariant_iterates {S : Type} (step : S → S) (P : S → Prop)
    (sound : ∀ s, P s → P (step s)) (n : Nat) (s : S) (h : P s) :
    P (run step n s) := by
  induction n generalizing s with
  | zero => exact h
  | succ n ih => exact ih (step s) (sound s h)

-- Receipt integrity is a property of representations, not a theorem about a domain.
theorem observable_obstruction {A B : Type} (project : A → B) (query : A → Bool)
    (x y : A) (h : project x = project y) (neq : query x ≠ query y) :
    ¬ ∃ f : B → Bool, ∀ z, f (project z) = query z := by
  rintro ⟨f,hf⟩
  apply neq
  exact (hf x).symm.trans ((congrArg f h).trans (hf y))
def commit (events : List (Bool × Nat)) : List Nat :=
  events.filterMap (fun e => if e.1 then some e.2 else none)
theorem reject_preserves_commit (events : List (Bool × Nat)) (n : Nat) :
    commit ((false,n)::events) = commit events := by rfl
theorem commit_collision : commit [(false,1),(true,2)] = commit [(true,2)] := by rfl
theorem attempts_distinct : ([(false,1),(true,2)] : List (Bool × Nat)) ≠ [(true,2)] := by decide
-- Quantifier-swap audit: the uniform witness implies pointwise witnesses,
-- whereas the converse fails on Bool with equality.
theorem uniform_implies_pointwise {A B : Type} (R : A → B → Prop)
    (h : ∃ b, ∀ a, R a b) : ∀ a, ∃ b, R a b := by
  rcases h with ⟨b,hb⟩
  intro a
  exact ⟨b,hb a⟩
theorem swap_countermodel : (∀ a : Bool, ∃ b : Bool, a = b) ∧
    ¬ (∃ b : Bool, ∀ a : Bool, a = b) := by
  constructor
  · intro a; exact ⟨a,rfl⟩
  · rintro ⟨b,h⟩
    cases b
    · have hh := h true; contradiction
    · have hh := h false; contradiction
#print axioms uniform_implies_pointwise
#print axioms swap_countermodel
#print axioms inverse_forward
#print axioms forward_inverse
#print axioms forward_injective
#print axioms missing_proof
#print axioms rolePass_binds
#print axioms unknown_rejected
#print axioms wrong_claim_rejected
#print axioms zero_artifact_rejected
#print axioms invariant_iterates
#print axioms observable_obstruction
#print axioms reject_preserves_commit
#print axioms commit_collision
#print axioms attempts_distinct
end ProofMemory
