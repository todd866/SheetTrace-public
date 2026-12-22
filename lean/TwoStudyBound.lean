-- Exact arithmetic on a common integer scale. The identity bounds
-- two terms of Cochran's Q regardless of the fitted centre.
namespace TwoStudyBound

theorem identity (a b x y m : Int) :
    (a+b)*(a*(x-m)^2+b*(y-m)^2) =
    a*b*(x-y)^2 + (a*(x-m)+b*(y-m))^2 := by
  grind

theorem lower (a b x y m : Int) :
    a*b*(x-y)^2 ≤ (a+b)*(a*(x-m)^2+b*(y-m)^2) := by
  rw [identity]
  have h : ∀ z : Int, 0 ≤ z^2 := by
    intro z
    rw [Int.pow_succ, Int.pow_one]
    by_cases hz : 0 ≤ z
    · exact Int.mul_nonneg hz hz
    · have hn : 0 ≤ -z := by omega
      rw [show z * z = -z * -z by grind]
      exact Int.mul_nonneg hn hn
  exact Int.le_add_of_nonneg_right (h _)

-- With at least 600 per study each precision is at least 2402.
-- Even 0.426 separation on the half-angle scale forces Q > 200.
theorem threshold : 2402 * 426^2 > 2 * 200 * 1000^2 := by decide

#print axioms lower
#print axioms threshold
end TwoStudyBound
