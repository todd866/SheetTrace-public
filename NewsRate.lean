namespace NewsRate
-- Prior odds a:b. Positive likelihood ratio (13/18)/(32/231).
def displays367 (a b : Nat) : Prop :=
  733 * (3003*a + 576*b) ≤ 2000 * (3003*a) ∧
  2000 * (3003*a) ≤ 735 * (3003*a + 576*b)

theorem ten : displays367 1 9 := by unfold displays367; omega
theorem cohort : ¬ displays367 18 231 := by unfold displays367; omega

-- The NEWS row alone confines a/(a+b) to (9.98%,10.03%).
theorem constrain (a b : Nat) (total : 0 < a+b) (h : displays367 a b) :
    998 * (a+b) < 10000*a ∧ 10000*a < 1003 * (a+b) := by
  unfold displays367 at h
  omega

#print axioms ten
#print axioms cohort
#print axioms constrain
end NewsRate
