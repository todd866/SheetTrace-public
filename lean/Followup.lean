import Std

namespace SheetTrace.Followup

-- A fixed cohort, with no entry or re-entry after time zero.
structure Transition (before after : Nat) where
  deaths : Nat
  censored : Nat
  balance : before = after + deaths + censored

theorem decreasing {b a : Nat} (h : Transition b a) : a ≤ b := by
  have := h.balance
  omega

theorem panelC (h : Transition 92 96) : False := by
  have := decreasing h
  omega

-- Unmatched participants also form a closed cohort if the matched set
-- is fixed without replacement and the follow-up definitions agree.
theorem nested {b a u v : Nat} (hb : u ≤ b) (ha : v ≤ a)
    (rest : Transition (b-u) (a-v)) : u + a ≤ v + b := by
  have := decreasing rest
  omega

theorem firstSix (rest : Transition (180-83) (175-76)) : False := by
  have := decreasing rest
  omega

-- Risk difference on the common denominator 180 * 156.
def contrast (x y : Nat) : Int := (45 + (x:Int))*156 - (38 + (y:Int))*180

theorem bounds (x y : Nat) (hx : x ≤ 56) (hy : y ≤ 17) :
    contrast 0 17 ≤ contrast x y ∧ contrast x y ≤ contrast 56 0 := by
  unfold contrast
  omega

theorem sign : contrast 0 0 > 0 ∧ contrast 0 1 = 0 ∧ contrast 0 2 < 0 := by
  unfold contrast
  decide

end SheetTrace.Followup
