import Std

namespace SheetTrace

-- A measurement preserves a chosen action on the states of interest exactly
-- when every pair it merges has the same action. A default handles unused values.
theorem decisionFactors {State Measurement Action : Type}
    (measure : State → Measurement) (best : State → Action) (fallback : Action) :
    (∃ rule : Measurement → Action, ∀ s, rule (measure s) = best s) ↔
      (∀ s t, measure s = measure t → best s = best t) := by
  classical
  constructor
  · rintro ⟨rule, ok⟩ s t eq
    rw [← ok s, ← ok t, eq]
  · intro same
    let rule := fun y => if h : ∃ s, measure s = y then best (Classical.choose h) else fallback
    refine ⟨rule, ?_⟩
    intro s
    have h : ∃ t, measure t = measure s := ⟨s, rfl⟩
    simp only [rule, dite_eq_left h]
    exact same _ _ (Classical.choose_spec h)

-- The treated favourable counts in a hypothetical subgroup and its complement.
-- The comparator split (81/101, 322/404) is identical in both constructions.
def compatible (x y : Nat) : Prop :=
  x ≤ 114 ∧ y ≤ 456 ∧ x+y = 463 ∧ 114+456 = 570 ∧
  81 ≤ 101 ∧ 322 ≤ 404 ∧ 81+322 = 403 ∧ 101+404 = 505

theorem oppositeContrasts :
    compatible 96 367 ∧ compatible 86 377 ∧
    96*101 > 81*114 ∧ 86*101 < 81*114 := by
  unfold compatible
  decide

-- Even with the subgroup denominators and comparator cells given, the treated
-- total cannot determine the sign of the subgroup's observed rate difference.
theorem signNotIdentified :
    ¬ ∃ rule : Nat → Bool, ∀ x y, compatible x y →
      rule (x+y) = decide (x*101 > 81*114) := by
  rintro ⟨rule, correct⟩
  have h := correct 96 367 oppositeContrasts.1
  have k := correct 86 377 oppositeContrasts.2.1
  change rule 463 = true at h
  change rule 463 = false at k
  simp [h] at k

end SheetTrace

namespace SheetTrace.Rapid

-- x and y count primary events among six and five people removed.
-- Only the two subgroup interpretations in ST-013 are considered.
theorem literalLower (x y : Nat) (hx : x ≤ 6) (hy : y ≤ 5) :
    (14-x)*120 < (26-y)*107 := by omega

theorem swappedBothSigns :
    (23-6)*107 < (26-0)*109 ∧ (23-0)*107 > (26-5)*109 := by decide

-- No deaths in the therapeutic Brazil arm, four in the prophylactic arm.
theorem deathOrder (z : Nat) (hz : z ≤ 4) :
    2*120 < (9-z)*107 ∧ 2*107 < (9-z)*109 := by omega

end SheetTrace.Rapid

namespace SheetTrace.Prone

-- Conditional on intubation being a subset of the trial's ventilation endpoint.
theorem excess (a b : Nat) (ha : a ≤ 6) (hb : b ≤ 5) :
    12 ≤ 18 - a ∧ 12 ≤ 17 - b ∧ 24 ≤ 35 - (a+b) := by omega

-- Even the direction of the trial's crude intubation contrast is unidentified
-- from these two upper bounds alone. Both witnesses use positive counts.
theorem bothDirections :
    ∃ a b c d : Nat, a ≤ 6 ∧ b ≤ 5 ∧ c ≤ 6 ∧ d ≤ 5 ∧
      a*122 < b*126 ∧ c*122 > d*126 := by
  exact ⟨1, 5, 6, 1, by decide⟩

end SheetTrace.Prone

namespace SheetTrace.Lsalt

-- Rounding to 90.3 percent requires 0.9025 ≤ 27/n ≤ 0.9035.
theorem noDenominator (n : Nat) :
    ¬ (9025*n ≤ 270000 ∧ 270000 ≤ 9035*n) := by omega

-- Frequencies for days 0, 9, 22, 28 and 0, 3, 4, 23, 28 respectively.
def feasible (p t : Nat) : Prop :=
  (∃ a b c d : Nat, a ≤ 2 ∧ b ≤ 8 ∧ c ≤ 2 ∧ d ≤ 19 ∧
    a+b+c+d = 18 ∧ 9*b+22*c+28*d = p) ∧
  (∃ a b c d e : Nat, a ≤ 1 ∧ b ≤ 1 ∧ c ≤ 1 ∧ d ≤ 16 ∧ e ≤ 11 ∧
    a+b+c+d+e = 10 ∧ 3*b+4*c+23*d+28*e = t)

theorem subsetContrast :
    feasible 322 246 ∧ feasible 504 168 ∧
    246*18 > 322*10 ∧ 168*18 < 504*10 := by
  exact ⟨⟨⟨2,6,2,8,by decide⟩,⟨0,0,1,2,7,by decide⟩⟩,
         ⟨⟨0,0,0,18,by decide⟩,⟨1,1,1,7,0,by decide⟩⟩,by decide⟩

end SheetTrace.Lsalt

namespace SheetTrace.Severity

-- If the three displayed age means are rounded to hundredths, even their
-- lower endpoints give a total above the overall upper endpoint (milli-years).
theorem ageConflict (a b c overall : Nat)
    (ha : 43015 ≤ a) (hb : 44265 ≤ b) (hc : 52665 ≤ c) (ho : overall ≤ 43925) :
    180 * overall < 81*a + 60*b + 39*c := by omega

-- Counts in the CRP row, ordered TP, FN, TN, FP. Identical four rates
-- can coexist with different denominators.
theorem scaledRates :
    12*39 = 36*13 ∧ 33*141 = 99*47 ∧
    12*(36+42) = 36*(12+14) ∧ 33*(99+3) = 99*(33+1) := by decide

end SheetTrace.Severity

namespace SheetTrace.Reporting

-- Same count pair, opposite rankings of the fraction of opportunities reported.
theorem countsDoNotRank :
    ¬ ∃ rank : Nat → Nat → Bool, ∀ a b m n : Nat,
      0 < a → 0 < b → a ≤ m → b ≤ n → rank a b = decide (a*n > b*m) := by
  rintro ⟨rank, ok⟩
  have x := ok 20 30 25 100 (by decide) (by decide) (by decide) (by decide)
  have y := ok 20 30 100 40 (by decide) (by decide) (by decide) (by decide)
  change rank 20 30 = true at x
  change rank 20 30 = false at y
  simp [x] at y

end SheetTrace.Reporting

namespace SheetTrace.Ventilation

-- All examples have a single intubation, between the two later P/F readings.
-- Hold admission, diagnosis and discharge status fixed.
def summaryPF (before after : Nat) := (200, 160, min before after, true, true)

theorem minimumCannotDateNadir :
    ¬ ∃ infer : (Nat × Nat × Nat × Bool × Bool) → Bool,
      ∀ before after : Nat, 0 < before → 0 < after →
        before < 160 → after < 160 → before ≠ after →
        infer (summaryPF before after) = decide (before < after) := by
  rintro ⟨infer, ok⟩
  have x := ok 70 130 (by decide) (by decide) (by decide) (by decide) (by decide)
  have y := ok 130 70 (by decide) (by decide) (by decide) (by decide) (by decide)
  change infer (200, 160, 70, true, true) = true at x
  change infer (200, 160, 70, true, true) = false at y
  simp [x] at y

end SheetTrace.Ventilation
