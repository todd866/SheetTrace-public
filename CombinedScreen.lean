namespace CombinedScreen

-- Among non-cases let a,b,c,d count both positive, first only, second only, neither.
-- The denominator a+b+c+d is common to the three specificity numerators.
theorem order (_a b c d : Nat) :
    d ≤ c+d ∧ c+d ≤ b+c+d ∧ d ≤ b+d ∧ b+d ≤ b+c+d := by omega

-- Rounding even to a whole percent cannot produce 24% AND and 68% OR.
theorem impossible (a b c d : Nat) (n : Nat) (_total : a+b+c+d = n) (pos : 0 < n)
    (both : 200*(b+c+d) ≤ 49*n) (either : 135*n ≤ 200*d) : False := by omega

-- Fix the counts reconstructed from sensitivity and PPV in 12 cases.
-- The additional calls are disjoint because AND positives are OR positives.
theorem extra (newCases newOthers : Nat)
    (cases : 6 + newCases = 12) (others : 6 + newOthers = 17) :
    newCases = 6 ∧ newOthers = 11 ∧ newCases + newOthers = 17 := by omega

#print axioms order
#print axioms impossible
#print axioms extra
end CombinedScreen
