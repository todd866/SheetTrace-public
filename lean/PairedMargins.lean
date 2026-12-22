-- Complete baseline observations, with one further follow-up of unknown baseline.
namespace PairedMargins

theorem bounds (pp pn np nn missingPositive : Nat)
    (a : pp + pn = 13) (b : np + nn = 11)
    (c : pp + np + missingPositive = 8) (m : missingPositive ≤ 1) :
    5 ≤ pn ∧ pn ≤ 13 ∧ pn = np + 5 + missingPositive ∧
    (pn - np)^2 ≤ 6 * (pn + np) := by
  have d : pn - np = 5 ∨ pn - np = 6 := by omega
  refine ⟨by omega, by omega, by omega, ?_⟩
  rcases d with h | h
  · rw [h]
    change 25 ≤ _
    omega
  · rw [h]
    change 36 ≤ _
    omega
end PairedMargins
#print axioms PairedMargins.bounds
