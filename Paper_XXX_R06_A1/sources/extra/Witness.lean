import Std
/- NOVA-Q OS · Paper XXX · R05 · Local extension, Lean 4.20.0.
   The integer comparisons below are for four specified rows.
   Input identity is checked separately by verify.py. The real estimates,
   root isolation and analytic Taylor remainder are in the manuscript. -/
namespace Nova.R05
set_option maxRecDepth 8192
set_option maxHeartbeats 4000000

structure Sample where
  index : Nat
  negFirst : Nat
  second : Nat
  floor57 : Nat

def a : Sample := ⟨4150, 639488031574691677745325507672721383520232, 1242276476159627593337071443884031745806039361255, 72571515953276205⟩
def b : Sample := ⟨6934, 639475238907710627354841000270789787384963, 1242276476157940422835498957505950985556972475174, 72571515953301664⟩
def c : Sample := ⟨6863, 1421993012187992183840644442738964475495718, 1242276579275218721401969898174976655563261035695, 72571514396182052⟩
def d : Sample := ⟨7887, 1421962849927679561461118754789076529362470, 1242276579271246947755523845537482296357847868579, 72571514396242066⟩

def base : Nat := 2^160
def scale : Nat := 2^57

/-- Separate positive and negative numerators. No rounded division. -/
structure Parts where
  pos : Nat
  neg : Nat
  den : Nat

def sums (m : Nat) : Nat → Parts
  | 0 => ⟨1,0,1⟩
  | k+1 =>
    let p := sums m k
    let factor := (k+1)*base
    let power := m^(k+1)
    if (k+1)%2 == 0 then
      ⟨factor*p.pos + power, factor*p.neg, factor*p.den⟩
    else
      ⟨factor*p.pos, factor*p.neg + power, factor*p.den⟩

def below (n : Nat) (p : Parts) : Prop :=
  4*p.den*n + scale*p.neg ≤ scale*(2*p.den + p.pos)
def above (n : Nat) (p : Parts) : Prop :=
  scale*(2*p.den + p.pos) < 4*p.den*(n+1) + scale*p.neg

def bounds (s : Sample) : Prop :=
  let delta := s.second + s.negFirst
  2 < delta ∧
  below s.floor57 (sums (5*(delta+2)) 79) ∧
  above s.floor57 (sums (5*(delta-2)) 80)
theorem taylorA : bounds a := by
  unfold bounds below above
  decide +kernel
theorem taylorB : bounds b := by
  unfold bounds below above
  decide +kernel
theorem taylorC : bounds c := by
  unfold bounds below above
  decide +kernel
theorem taylorD : bounds d := by
  unfold bounds below above
  decide +kernel

/-- Half-up rounded bin, for q ≤ 56 and n = floor (2^57 E). -/
def bin (n q : Nat) := (n / 2^(56-q) + 1) / 2
def same (u v : Sample) (q : Nat) : Bool := bin u.floor57 q == bin v.floor57 q

theorem cover : (List.range 42).all (fun q => same a b q || same c d q) = true := by
  decide +kernel

theorem exceptions :
    (List.range 42).filter (fun q => !(same a b q)) = [40] ∧
    (List.range 42).filter (fun q => !(same c d q)) = [39] := by
  decide +kernel

def decodes (decoder : Nat → Nat) (q : Nat) (s : Sample) : Prop :=
  decoder (bin s.floor57 q) = s.index

theorem noDecoder {q : Nat} (small : q < 42) (decoder : Nat → Nat) :
    ¬ (decodes decoder q a ∧ decodes decoder q b ∧
       decodes decoder q c ∧ decodes decoder q d) := by
  rintro ⟨ha,hb,hc,hd⟩
  have h := List.all_eq_true.mp cover q (List.mem_range.mpr small)
  simp only [same, Bool.or_eq_true, beq_iff_eq] at h
  rcases h with h | h
  · exact (show a.index ≠ b.index by decide) (ha.symm.trans ((congrArg decoder h).trans hb))
  · exact (show c.index ≠ d.index by decide) (hc.symm.trans ((congrArg decoder h).trans hd))

end Nova.R05
#print axioms Nova.R05.taylorA
#print axioms Nova.R05.taylorB
#print axioms Nova.R05.taylorC
#print axioms Nova.R05.taylorD
#print axioms Nova.R05.cover
#print axioms Nova.R05.exceptions
#print axioms Nova.R05.noDecoder
