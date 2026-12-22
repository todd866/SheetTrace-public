import Std

/-! Short proofs of steps used on the findings pages. Each block belongs to one finding, or to the two or three named above it.
    A proof covers the arithmetic only. That the numbers are the ones a paper prints was checked by reading the paper. -/

namespace SheetTrace.Lsalt

-- ST-015. Rounding to 90.3 percent requires 0.9025 ≤ 27/n ≤ 0.9035.
theorem noDenominator (n : Nat) :
    ¬ (9025*n ≤ 270000 ∧ 270000 ≤ 9035*n) := by omega

end SheetTrace.Lsalt

namespace SheetTrace.Severity

-- ST-016. Counts in the CRP row, ordered TP, FN, TN, FP. The same four rates come from groups of different size.
theorem scaledRates :
    12*39 = 36*13 ∧ 33*141 = 99*47 ∧
    12*(36+42) = 36*(12+14) ∧ 33*(99+3) = 99*(33+1) := by decide

end SheetTrace.Severity

namespace SheetTrace.Discharge

-- ST-020. 11 of the 15 bleeds were early and at most 3 of all bleeds were in the low-risk group.
theorem earlyBound (earlyHigh earlyLow : Nat)
    (total : earlyHigh + earlyLow = 11) (low : earlyLow ≤ 3) :
    8 ≤ earlyHigh ∧ earlyHigh ≤ 11 := by omega

end SheetTrace.Discharge

namespace SheetTrace.Stroke

-- ST-022. Cross-products for one event term after scaling both non-reference hazards by c.
-- a is event weight, b total non-reference risk, r reference risk.
theorem rising (a b r c : Nat) (ha : 0 < a) (hr : 0 < r) (hc : 1 < c) :
    a * (r + c*b) < c*a * (r + b) := by
  have h := Nat.mul_lt_mul_of_pos_right hc (Nat.mul_pos ha hr)
  grind

theorem flat (a b c : Nat) : a * (0 + c*b) = c*a * (0 + b) := by
  grind

end SheetTrace.Stroke

namespace SheetTrace.Duration

-- ST-023. People, then events, in the whole trial and in the group treated for over seven days.
theorem lostEvents : 365-348 = 17 ∧ 365-345 = 20 ∧
    (365-361)-(348-348) = 4 ∧ (365-357)-(345-339) = 2 := by decide

end SheetTrace.Duration

namespace SheetTrace.RegistryCounts

-- ST-027. The displayed Perepu comparison and the source point in opposite directions.
theorem oppositeDirections : 13 * 86 > 2 * 87 ∧ 13 * 86 < 18 * 87 := by decide

end SheetTrace.RegistryCounts

namespace SheetTrace.Ventilation

-- ST-028.
-- Nearest whole percentage, ties upward. These are constraints on possible
-- counts, conditional on the denominators, not a recovery of the source data.
def roundsTo (events total percent : Nat) : Prop :=
  (2 * percent - 1) * total ≤ 200 * events ∧ 200 * events < (2 * percent + 1) * total

theorem printedGroups (x y : Nat) :
    (roundsTo x 192 27 ∧ roundsTo y 81 56) ↔
    ((x = 51 ∨ x = 52) ∧ y = 45) := by
  unfold roundsTo
  omega

end SheetTrace.Ventilation

namespace SheetTrace.TrialReports

-- ST-029. A nested report adds no members to its parent population.
theorem removeNested {Person : Type} (parent nested other : Person → Prop)
    (included : ∀ p, nested p → parent p) (p : Person) :
    (parent p ∨ nested p ∨ other p) ↔ (parent p ∨ other p) := by
  constructor
  · rintro (h | h | h)
    · exact Or.inl h
    · exact Or.inl (included p h)
    · exact Or.inr h
  · rintro (h | h)
    · exact Or.inl h
    · exact Or.inr (Or.inr h)

end SheetTrace.TrialReports

namespace SheetTrace.Cabins

-- ST-034.
-- Observed treatment events in C and control events in B, followed by
-- the two *unobserved* counts under the reverse assignment.
structure Schedule where
  treatC : Nat
  controlB : Nat
  treatB : Nat
  controlC : Nat

def observed (s : Schedule) := (s.treatC, s.controlB)
def fewerUnderTreatment (s : Schedule) : Bool :=
  decide (s.treatC + s.treatB < s.controlB + s.controlC)

-- Each potential count is feasible in a cabin of size 204.
-- The two schedules give the same realized table and opposite total effects.
theorem signUnknown :
    ¬ ∃ rule : Nat × Nat → Bool, ∀ s : Schedule,
      observed s = (5,16) → s.treatB ≤ 204 → s.controlC ≤ 204 →
      rule (observed s) = fewerUnderTreatment s := by
  rintro ⟨rule,h⟩
  have a := h ⟨5,16,16,10⟩ rfl (by decide) (by decide)
  have b := h ⟨5,16,21,5⟩ rfl (by decide) (by decide)
  change rule (5,16) = true at a
  change rule (5,16) = false at b
  simp [a] at b

end SheetTrace.Cabins

namespace SheetTrace.Overlap

-- ST-037. The two sets are drawn from a single 240-person randomisation.
-- Partition one source population by membership in two analysis sets.
theorem minimumShared (leftOnly rightOnly shared neither population : Nat)
    (all : leftOnly + rightOnly + shared + neither = population) :
    (leftOnly + shared) + (rightOnly + shared) - population ≤ shared := by
  omega

theorem hospitalStay (leftOnly rightOnly shared neither : Nat)
    (all : leftOnly + rightOnly + shared + neither = 240)
    (main : leftOnly + shared = 237)
    (follow : rightOnly + shared = 144) :
    141 ≤ shared ∧ shared ≤ 144 := by
  have bound := minimumShared _ _ _ _ _ all
  omega

end SheetTrace.Overlap

namespace SheetTrace.Scale

-- ST-039.
-- For centered observations, adding the squared difference gives twice
-- the sum of the component squares. Division by a shared positive
-- variance denominator preserves the inequality.
theorem observation (x y : Rat) :
    (x+y)*(x+y) + (x-y)*(x-y) = 2*(x*x+y*y) := by grind

-- In thousandths of a score unit, outward bounds for the component
-- SDs are 5195 and 7605, while the total SD is at least 13095.
theorem impossible (x y s : Rat)
    (hx : 0 ≤ x ∧ x ≤ 5195) (hy : 0 ≤ y ∧ y ≤ 7605)
    (hs : 13095 ≤ s) (necessary : s*s ≤ 2*(x*x+y*y)) : False := by
  have a : 0 ≤ (5195-x)*(5195+x) := by apply Rat.mul_nonneg <;> grind
  have b : 0 ≤ (7605-y)*(7605+y) := by apply Rat.mul_nonneg <;> grind
  have c : 0 ≤ (s-13095)*(s+13095) := by apply Rat.mul_nonneg <;> grind
  grind

end SheetTrace.Scale

namespace SheetTrace.EventInformation

-- ST-047, ST-052 and ST-053.
-- Four times the information from a binary risk set is at most one.
-- p is its fitted, risk-weighted proportion. This is the algebraic
-- step only. Model choice and numerical tail probabilities are external.
theorem single (p : Rat) : 4 * (p * (1-p)) ≤ 1 := by
  have h : 0 ≤ (2*p-1)*(2*p-1) := by
    by_cases a : 1 ≤ 2*p
    · apply Rat.mul_nonneg <;> grind
    · have : 0 ≤ (1-2*p)*(1-2*p) := by apply Rat.mul_nonneg <;> grind
      grind
  grind

theorem total (ps : List Rat) :
    4 * (ps.map (fun p => p * (1-p))).sum ≤ (ps.length : Rat) := by
  induction ps with
  | nil => simp
  | cons p ps ih =>
    have h := single p
    simp only [List.map_cons,List.sum_cons,List.length_cons]
    grind

-- In ordinary logistic regression with an intercept the information
-- after nuisance adjustment cannot exceed the weighted residual sum
-- for the constant prediction 1/2 of a zero-one predictor.
theorem centeredBinary (ps : List Rat) (info : Rat)
    (residual : 4*info ≤ (ps.map (fun p => p*(1-p))).sum) :
    16*info ≤ (ps.length : Rat) := by
  have h := total ps
  grind

end SheetTrace.EventInformation

namespace SheetTrace.Cardiac

-- ST-050.
-- For a/b rounded to three decimal places, permit both half-unit ties.
def fits (a b target : Nat) : Bool :=
  decide (0 < b ∧ (2*target-1)*b ≤ 2000*a ∧ 2000*a ≤ (2*target+1)*b)

-- i of 43 discharges are in the first group; deaths fill the remaining cells.
def possible (n m target : Nat) : Bool :=
  (List.range 44).any fun i =>
    let j := 43-i
    let a := (n-i)*j
    let b := (m-j)*i
    i < n && j < m && (fits a b target || fits b a target)

theorem sexMargins : possible 351 149 618 = false := by decide
theorem severityMargins : possible 467 33 2621 = false := by decide

end SheetTrace.Cardiac

namespace SheetTrace.Shared

-- ST-055. d and s count deaths and survivors common to both analyses.
def feasible (d s : Nat) : Prop :=
  d ≤ 214 ∧ s ≤ 520 ∧ 1559 - (d+s) ≤ 1102

theorem limits (d s : Nat) (h : feasible d s) :
    457 ≤ d+s ∧ d+s ≤ 734 ∧
    227*(1559-(d+s)) ≤ 1102*(441-d) ∧
    1039*(441-d) ≤ 441*(1559-(d+s)) := by
  unfold feasible at h
  omega

end SheetTrace.Shared

namespace SheetTrace.Heterogeneity

-- ST-061. Units of 0.001. Gap at least 40 after rounding.
-- Each 95% interval half-width at most 25, so SE < 13 under a
-- conventional normal interval. q includes both squared residuals
-- with their inverse-variance weights, plus other nonnegative terms.
theorem twoCountryFloor (a b m q : Rat) (gap : 40 ≤ b-a)
    (weights : (a-m)*(a-m)+(b-m)*(b-m) ≤ 169*q) :
    800 ≤ 169*q := by
  have d : 0 ≤ (b-a-40)*(b-a+40) := by apply Rat.mul_nonneg <;> grind
  have s : 0 ≤ (a+b-2*m)*(a+b-2*m) := by
    rcases show 0 ≤ a+b-2*m ∨ a+b-2*m ≤ 0 by grind with h|h
    · exact Rat.mul_nonneg h h
    · have t : 0 ≤ (2*m-a-b)*(2*m-a-b) := by apply Rat.mul_nonneg <;> grind
      grind
  grind

end SheetTrace.Heterogeneity
