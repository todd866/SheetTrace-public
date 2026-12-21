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
