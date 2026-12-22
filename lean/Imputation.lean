import Std

namespace SheetTrace.Imputation

-- In a completed file each unresolved binary status adds at most one.
-- Repeating imputation does not multiply the number of distinct people.
theorem capacity (observed missing : Nat) (totals : List Nat)
    (cap : ∀ n ∈ totals, n ≤ observed + missing) :
    totals.sum ≤ totals.length * (observed + missing) := by
  induction totals with
  | nil => simp
  | cons a xs ih =>
    have ha := cap a (by simp)
    have hb := ih (fun n hn => cap n (by simp [hn]))
    simp only [List.sum_cons, List.length_cons, Nat.succ_mul]
    omega

-- A mean displayed as r hundredths can be at most half a unit higher
-- than the actual mean (both ties allowed).
def Fits (observed missing r : Nat) : Prop :=
  2*r ≤ 200*(observed+missing)+1

theorem needed (observed missing r : Nat) (totals : List Nat)
    (positive : 0 < totals.length)
    (cap : ∀ n ∈ totals, n ≤ observed + missing)
    (rounding : 2*r*totals.length ≤ 200*totals.sum + totals.length) :
    Fits observed missing r := by
  apply Nat.le_of_mul_le_mul_right _ positive
  have h := Nat.mul_le_mul_left 200 (capacity observed missing totals cap)
  rw [Nat.mul_comm totals.length, ← Nat.mul_assoc] at h
  rw [Nat.add_mul, Nat.one_mul]
  omega

theorem arms (a b : Nat) (ha : Fits 17 a 1985) (hb : Fits 26 b 2786) :
    3 ≤ a ∧ 2 ≤ b ∧ 5 ≤ a+b := by
  unfold Fits at *
  omega

theorem versions (a b c d : Nat) (ha : Fits 7 a 851) (hb : Fits 11 b 1212)
    (hc : Fits 10 c 1134) (hd : Fits 15 d 1574) :
    2 ≤ a ∧ 2 ≤ b ∧ 2 ≤ c ∧ 1 ≤ d ∧ 7 ≤ a+b+c+d := by
  unfold Fits at *
  omega

-- Jointly exclusive first events. Two rounded mean counts per arm.
def Joint (observed missing adverse discharge : Nat) : Prop :=
  2*(adverse+discharge) ≤ 200*(observed+missing)+2

theorem firstEvents (a b : Nat) (ha : Joint (17+93) a 1985 10094)
    (hb : Joint (26+71) b 2786 7591) :
    11 ≤ a ∧ 7 ≤ b ∧ 18 ≤ a+b := by
  unfold Joint at *
  omega

end SheetTrace.Imputation

namespace SheetTrace.Imputation
theorem discharge (a b : Nat) (ha : Fits 93 a 10094) (hb : Fits 71 b 7591) :
    8 ≤ a ∧ 5 ≤ b ∧ 13 ≤ a+b := by
  unfold Fits at *
  omega
end SheetTrace.Imputation
