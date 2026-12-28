import Std

/-!
Paper XXX. Integer cyclic phase coordinates and a reversible two-bit control.
The scalar observable is the sum of squares. No physical evolution is assumed.
-/

namespace Nova.Sphere

abbrev Point := Int × Int × Int

def F (p : Point) : Point := (p.2.2, p.1, p.2.1)
def B (p : Point) : Point := (p.2.1, p.2.2, p.1)

theorem B_after_F : (B ∘ F) = id := rfl
theorem F_after_B : (F ∘ B) = id := rfl
theorem F_squared : (F ∘ F) = B := rfl
theorem F_cubed : (F ∘ F ∘ F) = id := rfl

def normSq (p : Point) : Int :=
  p.1 * p.1 + p.2.1 * p.2.1 + p.2.2 * p.2.2

theorem F_preserves_normSq (p : Point) : normSq (F p) = normSq p := by
  rcases p with ⟨x,y,z⟩
  exact (Int.add_assoc (z*z) (x*x) (y*y)).trans (Int.add_comm (z*z) (x*x + y*y))

theorem B_preserves_normSq (p : Point) : normSq (B p) = normSq p :=
  (F_preserves_normSq (F p)).trans (F_preserves_normSq p)

/-- Two different points of one orbit share the same scalar value. -/
theorem scalar_collision :
    F (1,0,0) = (0,1,0) ∧
    normSq (1,0,0) = normSq (0,1,0) ∧
    ((1,0,0) : Point) ≠ (0,1,0) := by
  decide

theorem no_scalar_decoder :
    ¬ ∃ d : Int → Point, ∀ p : Point, d (normSq p) = p := by
  rintro ⟨d,hd⟩
  exact scalar_collision.2.2
    ((hd (1,0,0)).symm.trans ((congrArg d scalar_collision.2.1).trans (hd (0,1,0))))

/-- First coordinate is the device, second coordinate the environment. -/
def swap {α : Type} (p : α × α) : α × α := (p.2, p.1)

theorem swap_involution {α : Type} (p : α × α) : swap (swap p) = p := rfl

def deviceOnly (p : Bool × Bool) : Bool := (swap p).1

theorem retained_environment (p : Bool × Bool) : (swap p).2 = p.1 := rfl

theorem device_collision :
    deviceOnly (false,false) = deviceOnly (true,false) ∧
    (swap (false,false)).2 ≠ (swap (true,false)).2 := by
  decide

/-- Even if the initial environment bit is known, the retained device
    coordinate cannot recover both possible initial device bits. -/
theorem no_device_decoder (e : Bool) :
    ¬ ∃ d : Bool → Bool, ∀ b : Bool, d (deviceOnly (b,e)) = b := by
  rintro ⟨d,hd⟩
  have h : false = true := (hd false).symm.trans (hd true)
  cases h

end Nova.Sphere

#print axioms Nova.Sphere.B_after_F
#print axioms Nova.Sphere.F_after_B
#print axioms Nova.Sphere.F_squared
#print axioms Nova.Sphere.F_cubed
#print axioms Nova.Sphere.F_preserves_normSq
#print axioms Nova.Sphere.B_preserves_normSq
#print axioms Nova.Sphere.scalar_collision
#print axioms Nova.Sphere.no_scalar_decoder
#print axioms Nova.Sphere.swap_involution
#print axioms Nova.Sphere.retained_environment
#print axioms Nova.Sphere.device_collision
#print axioms Nova.Sphere.no_device_decoder

namespace Nova.Sphere

def step (a : Point → Bool) (p : Point) : Point := if a p then F p else B p
def undo (a : Point → Bool) (p : Point) : Point := if a p then B p else F p

theorem feedback_inverse (a : Point → Bool) (h : ∀ p, a (F p) = a p) (p : Point) :
    undo a (step a p) = p ∧ step a (undo a p) = p := by
  have hb : a (B p) = a p := (h (F p)).trans (h p)
  cases ha : a p <;> simp only [step,undo,ha,Bool.false_eq_true,if_false,if_true,h,hb]
  all_goals exact ⟨rfl,rfl⟩

def switchByX (p : Point) : Bool := decide (p.1 > 0)

theorem feedback_collision :
    ((1,0,0) : Point) ≠ ((0,0,1) : Point) ∧
    step switchByX (1,0,0) = step switchByX (0,0,1) := by decide

end Nova.Sphere
#print axioms Nova.Sphere.feedback_inverse
#print axioms Nova.Sphere.feedback_collision
