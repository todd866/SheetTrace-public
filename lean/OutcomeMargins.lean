-- ST-094. Hold fixed the sex margin (278 users, 225 non-users),
-- 11 deaths and 492 recoveries. The printed D cells are 4, 7, 271, 221.
namespace OutcomeMargins

def feasible (a b c d : Nat) : Prop :=
  a + b = 11 ∧ c + d = 492 ∧ a + c = 278 ∧ b + d = 225

def edits (a b c d : Nat) : Nat :=
  (if a = 4 then 0 else 1) + (if b = 7 then 0 else 1) +
  (if c = 271 then 0 else 1) + (if d = 221 then 0 else 1)

theorem minimum (a b c d : Nat) (h : feasible a b c d) :
    2 ≤ edits a b c d ∧ (edits a b c d = 2 ↔ a = 4 ∨ a = 7) := by
  unfold feasible at h
  unfold edits
  by_cases ha : a = 4 <;> by_cases hb : b = 7 <;> by_cases hc : c = 271 <;> by_cases hd : d = 221 <;> simp [ha,hb,hc,hd] <;> omega

theorem opposite :
    (feasible 4 7 274 218 ∧ edits 4 7 274 218 = 2 ∧ 4*225 < 7*278) ∧
    (feasible 7 4 271 221 ∧ edits 7 4 271 221 = 2 ∧ 7*225 > 4*278) := by
  unfold feasible edits
  decide

theorem zinc (a : Nat) : a + 259 ≠ 239 := by omega

#print axioms minimum
#print axioms opposite
end OutcomeMargins
