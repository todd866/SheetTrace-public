namespace PredictiveDirection
-- Cross-multiply a/(a+b) + d/(c+d) > 1. Assumes positive denominators
-- for the fraction interpretation. The polynomial identity also covers weights
-- scaled to nonnegative integers.
def above (a b c d : Nat) : Prop :=
  (a+b)*(c+d) < a*(c+d) + d*(a+b)

theorem determinant (a b c d : Nat) : above a b c d ↔ b*c < a*d := by
  unfold above
  simp only [Nat.mul_add, Nat.mul_comm]
  omega

theorem same (tp fn fp tn : Nat) :
    above tp fn fp tn ↔ above tp fp fn tn := by
  rw [determinant, determinant, Nat.mul_comm fn fp]

#print axioms same
end PredictiveDirection
