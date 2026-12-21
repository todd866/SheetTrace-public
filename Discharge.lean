-- ST-144. All integer completions of the missing intervention outcomes.
namespace Discharge

-- For 39 controls and 37 intervention participants, compare Pearson's
-- statistic to a rational threshold k/100. Square via an unsigned distance.
def above (a b k : Nat) : Bool :=
  let d := (37*a - 39*b) + (39*b - 37*a)
  decide (100*76*d^2 > k*39*37*(a+b)*(76-(a+b)))

def accepted (a b k : Nat) : List Nat :=
  (List.range 9).filter (fun i => above a (b+i) k)

-- Cross-check both ends of the bracket around the df=1 critical value.
theorem completions :
    ∀ k ∈ [384,385], accepted 16 5 k = [0,1,2] ∧
      accepted 6 0 k = [0] ∧ accepted 26 7 k = List.range 9 := by
  simp only [List.mem_cons, List.not_mem_nil, or_false]
  intro k hk
  rcases hk with rfl | rfl <;> decide

theorem sign (i : Nat) (hi : i ≤ 8) :
    39*(5+i) < 37*16 ∧ 39*(7+i) < 37*26 ∧
    (39*i > 37*6 ↔ 6 ≤ i) := by omega

#print axioms completions
#print axioms sign
end Discharge
