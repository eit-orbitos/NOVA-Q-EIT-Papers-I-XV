import Std
namespace Nova
inductive Problem where
  | bsd | rh | ym | ns | hodge | poincare | complexity
  deriving DecidableEq, Repr
inductive Layer where
  | processing | memory | quantum | thermal | topology | ledger
  deriving DecidableEq, Repr

def layer : Problem → Layer
  | .bsd => .memory
  | .rh => .ledger
  | .ym => .quantum
  | .ns => .thermal
  | .hodge | .poincare => .topology
  | .complexity => .processing

theorem layer_coverage (l : Layer) : ∃ p, layer p = l := by
  cases l
  · exact ⟨.complexity, rfl⟩
  · exact ⟨.bsd, rfl⟩
  · exact ⟨.ym, rfl⟩
  · exact ⟨.ns, rfl⟩
  · exact ⟨.hodge, rfl⟩
  · exact ⟨.rh, rfl⟩

-- DEF-NOVAQ-07. A sequence is an indexed readout. Its type promises no inverse.
structure HolographicEITBridge (E A H : Type) where
  algebra : E → A
  encode : A → H
  readout : H → Nat → Int

def Recovers {X Y Z : Type} (f : X → Y) (q : X → Z) (d : Y → Z) : Prop :=
  ∀ x, d (f x) = q x

theorem compatible {X Y Z : Type} {f : X → Y} {q : X → Z} {d : Y → Z}
    (h : Recovers f q d) {x y} (e : f x = f y) : q x = q y := by
  calc
    q x = d (f x) := (h x).symm
    _ = d (f y) := congrArg d e
    _ = q y := h y

theorem obstruct {X Y Z : Type} {f : X → Y} {q : X → Z} {x y}
    (e : f x = f y) (b : q x ≠ q y) : ¬ ∃ d, Recovers f q d := by
  rintro ⟨d, h⟩
  exact b (compatible h e)

theorem recover_on_image {X Y Z : Type} (f : X → Y) (q : X → Z)
    (h : ∀ a b, f a = f b → q a = q b) :
    ∃ d : {y : Y // ∃ x, f x = y} → Z, ∀ x, d ⟨f x, x, rfl⟩ = q x := by
  refine ⟨fun y => q (Classical.choose y.property), ?_⟩
  intro x
  exact h _ x (Classical.choose_spec (show ∃ w, f w = f x from ⟨x,rfl⟩))

-- DEF-NOVAQ-08. The transition model is deterministic. An event may include a seed.
structure Kernel (S E : Type) where
  step : S → E → S
  check : S → E → Bool

def run {S E : Type} (k : Kernel S E) (s : S) : List E → S :=
  List.foldl k.step s

theorem replay_append {S E : Type} (k : Kernel S E) (s : S) (u v : List E) :
    run k s (u ++ v) = run k (run k s u) v := by
  simp [run,List.foldl_append]

def commit {S E : Type} (k : Kernel S E) (s : S) (h : List E) (e : E) : S × List E :=
  if k.check s e then (k.step s e, h ++ [e]) else (s,h)

theorem commit_consistent {S E : Type} (k : Kernel S E) (s0 s : S) (h : List E)
    (e : E) (inv : run k s0 h = s) :
    run k s0 (commit k s h e).2 = (commit k s h e).1 := by
  unfold commit
  split
  · simp only [replay_append,inv]
    rfl
  · exact inv

theorem refuse {S E : Type} (k : Kernel S E) (s : S) (h : List E) (e : E)
    (r : k.check s e = false) : commit k s h e = (s,h) := by simp [commit,r]

-- Forward simulation of accepted words, given the one-step commuting square.
theorem commute_run {S T E : Type} (a : Kernel S E) (b : Kernel T E)
    (f : S → T) (h : ∀ s e, f (a.step s e) = b.step (f s) e)
    (w : List E) (s : S) : f (run a s w) = run b (f s) w := by
  induction w generalizing s with
  | nil => rfl
  | cons x xs ih =>
    change f (run a (a.step s x) xs) = run b (b.step (f s) x) xs
    rw [ih,h]

inductive Status where | pass | fail | openItem deriving DecidableEq, Repr
def allClear (xs : List Status) := xs.all (· == .pass)
theorem no_open (xs : List Status) (h : allClear xs = true) :
    Status.openItem ∉ xs := by
  intro he
  have hc := List.all_eq_true.mp h .openItem he
  contradiction
end Nova
#print axioms Nova.recover_on_image
#print axioms Nova.obstruct
#print axioms Nova.commit_consistent
#print axioms Nova.commute_run
#print axioms Nova.no_open
