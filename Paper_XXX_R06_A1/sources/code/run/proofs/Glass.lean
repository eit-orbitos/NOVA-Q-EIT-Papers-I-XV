import Std

/- NOVA Q / EIT · Papers XXIII and XXX · Article 6C unchanged.
   PRIVATE RESEARCH CANDIDATE — PUBLICATION HOLD.
   Evidence identifiers below are opaque references, not authenticators.
   No declaration here performs I/O, grants permissions or changes policy. -/
namespace Nova.Glass

inductive Role where
  | bsd | rh | ym | ns | topology | hodge | witness
  deriving Repr, DecidableEq

def nextRole : Role → Role
  | .bsd => .rh
  | .rh => .ym
  | .ym => .ns
  | .ns => .topology
  | .topology => .hodge
  | .hodge => .witness
  | .witness => .bsd

def roles : List Role := [.bsd,.rh,.ym,.ns,.topology,.hodge,.witness]

theorem roles_complete (r : Role) : r ∈ roles := by cases r <;> decide
theorem roles_unique : roles.Nodup := by decide

inductive Kind where
  | proof | enclosure | replay
  deriving Repr, DecidableEq

def kinds : List Kind := [.proof,.enclosure,.replay]

theorem kinds_complete (k : Kind) : k ∈ kinds := by cases k <;> decide

inductive State where
  | verified | unknown | rejected
  deriving Repr, DecidableEq

/-- The successor is determined by the source. A claim names an exact run,
    a versioned rule and both endpoint records. -/
structure Claim where
  source : Role
  runId : Nat
  ruleId : Nat
  inputId : Nat
  outputId : Nat
  deriving Repr, DecidableEq

structure Report where
  claim : Claim
  kind : Kind
  artifactId : Nat
  state : State
  deriving Repr, DecidableEq

structure Row where
  claim : Claim
  evidence : Kind → Option Report

abbrev Table := Role → Row

/-- A zero artifact reference is reserved for an empty reference. -/
def valid (c : Claim) (k : Kind) : Option Report → Bool
  | none => false
  | some e => decide (e.claim = c ∧ e.kind = k ∧ e.artifactId ≠ 0 ∧
                        e.state = .verified)

def edge (run : Nat) (t : Table) (r : Role) : Bool :=
  let c := (t r).claim
  decide (c.source = r ∧ c.runId = run ∧
          c.outputId = (t (nextRole r)).claim.inputId) &&
  kinds.all (fun k => valid c k ((t r).evidence k))

def technical (run : Nat) (t : Table) : Bool := roles.all (edge run t)

theorem edge_ok {run : Nat} {t : Table} (h : technical run t = true) (r : Role) :
    (t r).claim.source = r ∧ (t r).claim.runId = run ∧
    (t r).claim.outputId = (t (nextRole r)).claim.inputId ∧
    ∀ k, valid (t r).claim k ((t r).evidence k) = true := by
  have he := List.all_eq_true.mp h r (roles_complete r)
  simp only [edge, Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true] at he
  exact ⟨he.1.1, he.1.2.1, he.1.2.2, fun k => he.2 k (kinds_complete k)⟩

theorem report_ok {run : Nat} {t : Table} (h : technical run t = true)
    (r : Role) (k : Kind) :
    ∃ e, (t r).evidence k = some e ∧ e.claim = (t r).claim ∧
      e.kind = k ∧ e.artifactId ≠ 0 ∧ e.state = .verified := by
  have he := (edge_ok h r).2.2.2 k
  cases hs : (t r).evidence k with
  | none => simp [hs, valid] at he
  | some e =>
    refine ⟨e, rfl, ?_⟩
    simpa [hs, valid] using he

theorem invalid_blocks (run : Nat) {t : Table} (r : Role) (k : Kind)
    (bad : valid (t r).claim k ((t r).evidence k) = false) :
    technical run t = false := by
  cases ht : technical run t with
  | false => rfl
  | true =>
    have hh := (edge_ok ht r).2.2.2 k
    simp [bad] at hh

theorem missing_blocks (run : Nat) {t : Table} (r : Role) (k : Kind)
    (hole : (t r).evidence k = none) : technical run t = false :=
  invalid_blocks run r k (by simp [hole, valid])

theorem unresolved_blocks (run : Nat) {t : Table} (r : Role) (k : Kind)
    {e : Report} (atSlot : (t r).evidence k = some e) (held : e.state ≠ .verified) :
    technical run t = false :=
  invalid_blocks run r k (by simp [atSlot, valid, held])

theorem mismatch_blocks (run : Nat) {t : Table} (r : Role) (k : Kind)
    {e : Report} (atSlot : (t r).evidence k = some e) (bad : e.claim ≠ (t r).claim) :
    technical run t = false :=
  invalid_blocks run r k (by simp [atSlot, valid, bad])

theorem cut_blocks (run : Nat) {t : Table} (r : Role)
    (cut : (t r).claim.outputId ≠ (t (nextRole r)).claim.inputId) :
    technical run t = false := by
  cases ht : technical run t with
  | false => rfl
  | true => exact (cut (edge_ok ht r).2.2.1).elim

/-- A human reviews the full ordered table, including evidence references. -/
abbrev Snapshot := List (Claim × List (Option Report))

def snapshot (t : Table) : Snapshot :=
  roles.map fun r => ((t r).claim, kinds.map (t r).evidence)

private theorem row_eq {x y : Row} (hc : x.claim = y.claim)
    (he : x.evidence = y.evidence) : x = y := by
  cases x
  cases y
  simp_all

theorem snapshot_injective {t u : Table} (h : snapshot t = snapshot u) : t = u := by
  unfold snapshot at h
  funext r
  have same := Prod.mk.inj (List.map_inj_left.mp h r (roles_complete r))
  exact row_eq same.1 (funext fun k => List.map_inj_left.mp same.2 k (kinds_complete k))

structure Review where
  runId : Nat
  seen : Snapshot
  reviewerRef : Nat
  consent : Bool
  deriving Repr, DecidableEq

def reviewed (run : Nat) (t : Table) : Option Review → Bool
  | none => false
  | some h => technical run t && decide (h.runId = run ∧ h.seen = snapshot t ∧
                h.reviewerRef ≠ 0 ∧ h.consent = true)

theorem reviewed_requires_both {run : Nat} {t : Table} {rev : Option Review}
    (h : reviewed run t rev = true) :
    technical run t = true ∧ ∃ u, rev = some u ∧ u.runId = run ∧ u.seen = snapshot t ∧
      u.reviewerRef ≠ 0 ∧ u.consent = true := by
  cases rev with
  | none => simp [reviewed] at h
  | some u =>
    simp only [reviewed, Bool.and_eq_true, decide_eq_true_eq] at h
    exact ⟨h.1, u, rfl, h.2⟩

theorem cannot_reuse_review {run : Nat} {t u : Table} {rev : Review}
    (ok : reviewed run t (some rev) = true) (changed : t ≠ u) :
    reviewed run u (some rev) = false := by
  simp only [reviewed, Bool.and_eq_true, decide_eq_true_eq] at ok
  have stale : rev.seen ≠ snapshot u :=
    fun h => changed (snapshot_injective (ok.2.2.1.symm.trans h))
  simp [reviewed, stale]

theorem no_override {run : Nat} {t : Table} (blocked : technical run t = false)
    (rev : Option Review) : reviewed run t rev = false := by
  cases rev <;> simp [reviewed, blocked]

/-- An invariant is indexed by the role and the record. Its transport by
    locally validated steps must be proved independently for each application.
    The Boolean checks by themselves cannot establish this premise. -/
def LocalSound (t : Table) (P : Role → Nat → Prop) : Prop :=
  ∀ r, (∀ k, valid (t r).claim k ((t r).evidence k) = true) →
    P r (t r).claim.inputId → P (nextRole r) (t r).claim.outputId

def after : Nat → Role → Role
  | 0, r => r
  | n+1, r => nextRole (after n r)

theorem one_lap (r : Role) : after 7 r = r := by cases r <;> rfl

theorem compose {run : Nat} {t : Table} (ok : technical run t = true)
    {P : Role → Nat → Prop} (sound : LocalSound t P) {r : Role}
    (start : P r (t r).claim.inputId) (n : Nat) :
    P (after n r) (t (after n r)).claim.inputId := by
  induction n with
  | zero => exact start
  | succ n ih =>
    have h := (edge_ok ok (after n r)).2.2
    have step := sound (after n r) h.2 ih
    rw [h.1] at step
    exact step

end Nova.Glass
