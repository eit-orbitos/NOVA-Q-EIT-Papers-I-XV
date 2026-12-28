import Sphere

/-!
Paper XXX, Proposition 10.2. On any type with F³ = id, an action choosing
F or F² from the current point alone is injective exactly when the choice
is constant around each orbit. Fixed points require no separate exclusion.
No finiteness, continuity, metric, or hypothesis on the distribution of
states is used.
-/

namespace Nova.Sphere.Feedback

universe u
variable {α : Type u}

def act (f : α → α) (a : α → Bool) (p : α) : α :=
  if a p then f p else f (f p)

/-- A reverse step at p and a forward step at f p have the same target.
    Injectivity rules out this change of sign. -/
theorem reverse_propagates (f : α → α) (a : α → Bool)
    (hinj : ∀ p q, act f a p = act f a q → p = q)
    (p : α) (hp : a p = false) : a (f p) = false := by
  cases h : a (f p) with
  | false => rfl
  | true =>
    have he : act f a p = act f a (f p) := by
      rw [act, act, hp, h]
      rfl
    have eq := hinj p (f p) he
    exact (Bool.false_ne_true (hp.symm.trans ((congrArg a eq).trans h))).elim

theorem necessary (f : α → α) (hc : ∀ p, f (f (f p)) = p) (a : α → Bool)
    (hinj : ∀ p q, act f a p = act f a q → p = q) :
    ∀ p, a (f p) = a p := by
  intro p
  have advance := reverse_propagates f a hinj
  cases hp : a p with
  | false => exact advance p hp
  | true =>
    cases h : a (f p) with
    | true => rfl
    | false =>
      have ht := advance (f (f p)) (advance (f p) h)
      rw [hc, hp] at ht
      cases ht

theorem cube_return (f : α → α) (hc : ∀ p, f (f (f p)) = p) (a : α → Bool)
    (h : ∀ p, a (f p) = a p) :
    ∀ p, act f a (act f a (act f a p)) = p := by
  intro p
  cases hp : a p with
  | false =>
    have hr : ∀ x, a x = false → act f a x = f (f x) := by
      intro x hx
      rw [act, hx]
      rfl
    rw [hr p hp, hr _ ((h (f p)).trans ((h p).trans hp)), hc, hr _ ((h p).trans hp), hc]
  | true =>
    have hf : ∀ x, a x = true → act f a x = f x := by
      intro x hx
      rw [act, hx]
      rfl
    rw [hf p hp, hf _ ((h p).trans hp), hf _ ((h (f p)).trans ((h p).trans hp)), hc]

theorem criterion (f : α → α) (hc : ∀ p, f (f (f p)) = p) (a : α → Bool) :
    (∀ p q, act f a p = act f a q → p = q) ↔ (∀ p, a (f p) = a p) := by
  refine ⟨necessary f hc a, ?_⟩
  intro h p q he
  have ret := cube_return f hc a h
  exact (ret p).symm.trans ((congrArg (act f a) (congrArg (act f a) he)).trans (ret q))

/-- Specialization to the exact step and point type from Sphere.lean. -/
theorem step_iff (a : Point → Bool) :
    (∀ p q, step a p = step a q → p = q) ↔ (∀ p, a (F p) = a p) :=
  criterion F (fun p => congrFun F_cubed p) a

theorem step_cubed (a : Point → Bool) (h : ∀ p, a (F p) = a p) :
    ∀ p, step a (step a (step a p)) = p :=
  cube_return F (fun p => congrFun F_cubed p) a h

theorem step_has_inverse (a : Point → Bool)
    (hinj : ∀ p q, step a p = step a q → p = q) :
    ∀ p, undo a (step a p) = p ∧ step a (undo a p) = p :=
  feedback_inverse a ((step_iff a).mp hinj)

end Nova.Sphere.Feedback

#print axioms Nova.Sphere.Feedback.reverse_propagates
#print axioms Nova.Sphere.Feedback.necessary
#print axioms Nova.Sphere.Feedback.cube_return
#print axioms Nova.Sphere.Feedback.criterion
#print axioms Nova.Sphere.Feedback.step_iff
#print axioms Nova.Sphere.Feedback.step_cubed
#print axioms Nova.Sphere.Feedback.step_has_inverse
