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
