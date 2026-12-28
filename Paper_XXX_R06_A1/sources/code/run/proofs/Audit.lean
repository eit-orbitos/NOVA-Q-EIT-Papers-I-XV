import Glass

/- Fabricated identifiers for unit tests only. No human has signed this fixture. -/
namespace Nova.Glass.Tests

def identifier : Role → Nat
  | .bsd => 11
  | .rh => 22
  | .ym => 33
  | .ns => 44
  | .topology => 55
  | .hodge => 66
  | .witness => 77

def rowOf (c : Claim) : Row :=
  ⟨c, fun k => some ⟨c, k, c.inputId * 10 +
      (match k with | .proof => 1 | .enclosure => 2 | .replay => 3), .verified⟩⟩

def fixture (r : Role) : Row :=
  rowOf ⟨r, 400, 7, identifier r, identifier (nextRole r)⟩

def mockReview : Review := ⟨400, snapshot fixture, 19, true⟩

def mutate (r : Role) (k : Kind) (e : Option Report) : Table :=
  fun u => ⟨(fixture u).claim, fun j =>
    if u = r ∧ j = k then e else (fixture u).evidence j⟩

def negativeSuite : Bool :=
  roles.all fun r => kinds.all fun k =>
    let atState := fun s => some (Report.mk (fixture r).claim k 3 s)
    !(technical 400 (mutate r k none)) &&
    !(technical 400 (mutate r k (atState .unknown))) &&
    !(technical 400 (mutate r k (atState .rejected))) &&
    !(technical 400 (mutate r k (some ⟨(fixture (nextRole r)).claim, k, 3, .verified⟩)))

-- A fully populated local claim can still fail the last-to-first join.
def cut (r : Role) : Row :=
  if r = .witness then rowOf { (fixture r).claim with outputId := 1000 }
  else fixture r

-- A second table differs in one artifact, yet passes the technical checks.
def updated := mutate .bsd .proof (some ⟨(fixture .bsd).claim, .proof, 100, .verified⟩)

example : technical 400 fixture = true := by decide
example : reviewed 400 fixture (some mockReview) = true := by decide
example : reviewed 400 fixture none = false := by decide
example : reviewed 400 fixture (some { mockReview with consent := false }) = false := by decide
example : reviewed 400 fixture (some { mockReview with reviewerRef := 0 }) = false := by decide
example : technical 401 fixture = false := by decide
example : technical 400 cut = false := by decide
example : technical 400 updated = true := by decide
example : reviewed 400 updated (some mockReview) = false := by decide
example : reviewed 400 cut (some { mockReview with seen := snapshot cut }) = false := by decide

set_option maxHeartbeats 4000000 in
theorem all_84_mutations_blocked : negativeSuite = true := by decide

#print axioms report_ok
#print axioms compose
#print axioms cannot_reuse_review
#print axioms reviewed_requires_both
#print axioms all_84_mutations_blocked
#eval ("technical fixture", technical 400 fixture)
#eval ("missing review", reviewed 400 fixture none)
#eval ("closing link with mismatched endpoint", technical 400 cut)
#eval ("stale mock review", reviewed 400 updated (some mockReview))
#eval ("all direct mutations blocked", negativeSuite)
end Nova.Glass.Tests
