namespace OneGroup
-- With the first column fixed, no other integer count could round to this OR.
def fits (m n a b c : Nat) : Prop :=
  b ≤ n ∧ (2*c-1)*((m-a)*b) ≤ 200*(a*(n-b)) ∧
    200*(a*(n-b)) ≤ (2*c+1)*((m-a)*b)

theorem admission (b : Nat) : fits 33 1100 22 b 461 ↔ b = 333 := by
  unfold fits
  omega

theorem lab (b : Nat) : fits 34 136 16 b 395 ↔ b = 25 := by
  unfold fits
  omega

theorem ventilation (b : Nat) : fits 34 136 10 b 216 ↔ b = 22 := by
  unfold fits
  omega

-- Given 170 participants and both printed event counts, vary the group split.
theorem score (m : Nat) (h : 26 < m) (k : m < 107) :
    fits m (170-m) 26 63 330 ↔ m = 35 := by
  unfold fits
  omega
end OneGroup
