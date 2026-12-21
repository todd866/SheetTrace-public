-- ST-146. Pearson X², with or without a half-cell continuity correction.
namespace Comorbidity
def parts (a b : Nat) (corrected : Bool) : Nat × Nat :=
  let gap := (64*a - 159*b) + (159*b - 64*a)
  let twice := 2 * gap - (if corrected then 223 else 0)
  (223 * twice ^ 2, 4 * 159 * 64 * (a+b) * (223-a-b))

-- Compare both variants with the endpoints bracketing the df=1
-- ten-percent critical point. The quantile itself is checked in SciPy.
theorem screen (corrected : Bool) :
    let d := parts 29 20 corrected
    let h := parts 86 42 corrected
    0 < d.2 ∧ 0 < h.2 ∧
    100 * d.1 > 271 * d.2 ∧ 100 * h.1 < 270 * h.2 := by
  cases corrected <;> decide

#print axioms screen
end Comorbidity
