import Std

/-! A scan of inclusive integer intervals. The next lower bound is the
    successor of the previous high endpoint. -/
namespace Nova.Bins

structure Row where
  index : Nat
  lo : Nat
  hi : Nat

def scan (low top : Nat) : List Row → Bool
  | [] => decide (low ≤ top)
  | r :: rs => decide (low ≤ r.lo) && decide (r.lo ≤ r.hi) && scan (r.hi+1) top rs

def Verified (low top n : Nat) (xs : List Row) : Prop :=
  scan low top xs = true ∧ xs.length = n

theorem scan_append {a b c : Nat} {xs ys : List Row}
    (left : scan a b xs = true) (right : scan b c ys = true) :
    scan a c (xs ++ ys) = true := by
  induction xs generalizing a with
  | nil =>
    simp only [scan, decide_eq_true_eq] at left
    cases ys with
    | nil =>
      simp [scan] at right ⊢
      exact Nat.le_trans left right
    | cons y ys =>
      simp [scan] at right ⊢
      exact ⟨⟨Nat.le_trans left right.1.1, right.1.2⟩, right.2⟩
  | cons x xs ih =>
    simp [scan] at left ⊢
    exact ⟨left.1, ih left.2⟩

theorem join {a b c m n : Nat} {xs ys : List Row}
    (left : Verified a b m xs) (right : Verified b c n ys) :
    Verified a c (m+n) (xs ++ ys) := by
  exact ⟨scan_append left.1 right.1, by rw [List.length_append, left.2, right.2]⟩

theorem ordered {xs : List Row} {low top : Nat} (h : scan low top xs = true) :
    (∀ r ∈ xs, low ≤ r.lo ∧ r.lo ≤ r.hi) ∧
    xs.Pairwise (fun r s => r.hi < s.lo) := by
  induction xs generalizing low with
  | nil => simp
  | cons x xs ih =>
    simp [scan] at h
    obtain ⟨body, chain⟩ := ih h.2
    constructor
    · intro r hr
      rcases List.mem_cons.mp hr with rfl | hm
      · exact h.1
      · have ht := body r hm
        exact ⟨Nat.le_trans (Nat.le_trans h.1.1 h.1.2) (Nat.le_of_lt ht.1), ht.2⟩
    · exact List.pairwise_cons.mpr ⟨fun r hr => (body r hr).1, chain⟩

def Reads (r : Row) (z : Nat) : Prop := r.lo ≤ z ∧ z ≤ r.hi

def UniqueReadings (xs : List Row) : Prop :=
  ∀ r ∈ xs, ∀ s ∈ xs, ∀ z, Reads r z → Reads s z → r = s

theorem unique {xs : List Row} (h : xs.Pairwise (fun r s => r.hi < s.lo)) :
    UniqueReadings xs := by
  induction xs with
  | nil => simp [UniqueReadings]
  | cons x xs ih =>
    obtain ⟨first, tail⟩ := List.pairwise_cons.mp h
    intro r hr s hs z rz sz
    rcases List.mem_cons.mp hr with rfl | hm <;>
      rcases List.mem_cons.mp hs with rfl | hn
    · rfl
    · exact (Nat.not_lt_of_ge (Nat.le_trans sz.1 rz.2) (first s hn)).elim
    · exact (Nat.not_lt_of_ge (Nat.le_trans rz.1 sz.2) (first r hm)).elim
    · exact ih tail r hm s hn z rz sz

theorem certify {a b n : Nat} {xs : List Row} (h : Verified a b n xs) :
    xs.length = n ∧ (∀ r ∈ xs, r.lo ≤ r.hi) ∧
    xs.Pairwise (fun r s => r.hi < s.lo) ∧ UniqueReadings xs := by
  have result := ordered h.1
  exact ⟨h.2, fun r hr => (result.1 r hr).2, result.2, unique result.2⟩

end Nova.Bins

#print axioms Nova.Bins.scan_append
#print axioms Nova.Bins.join
#print axioms Nova.Bins.ordered
#print axioms Nova.Bins.unique
#print axioms Nova.Bins.certify
