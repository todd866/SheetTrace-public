namespace Cohorts

-- Nonnegative counts of deaths by mutually exclusive disease status.
theorem unionBound (cOnly dOnly both neither : Nat)
    (hc : cOnly + both = 288) (hd : dOnly + both = 237)
    (limit : both ≤ 195) :
    330 ≤ cOnly + dOnly + both + neither := by omega

-- Holding the two marginal death counts and the total fixed, even allowing
-- any split of the overlap, at least 207 of those who died had both.
theorem forced (cOnly dOnly both neither : Nat)
    (hc : cOnly + both = 288) (hd : dOnly + both = 237)
    (total : cOnly + dOnly + both + neither = 318) :
    207 ≤ both := by omega

-- A lower bound on total absolute edits of the four reported death counts.
theorem changes (c d b n : Int) (valid : c + d ≤ n + b) :
    23 ≤ (c-288).natAbs + (d-237).natAbs + (b-184).natAbs + (n-318).natAbs := by
  omega

theorem durationOverlap (shortOnly longOnly both neither : Nat)
    (hc : shortOnly + both = 359) (hd : longOnly + both = 387)
    (limit : shortOnly + longOnly + both + neither ≤ 532) :
    214 ≤ both := by omega

theorem oldest (withBoth withoutBoth : Nat)
    (total : withBoth + withoutBoth = 41) : withBoth < 56 := by omega

#print axioms changes
#print axioms durationOverlap
end Cohorts
