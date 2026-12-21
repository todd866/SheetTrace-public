namespace RepeatedSplit

-- The rounded-p to determinant step is numerical in the source checker.
-- The integer implications here use deliberately widened bounds.
theorem milan (a b : Nat) (total : a + b = 38)
    (lo : 1668 ≤ 309*a - 170*b ∨ 1668 ≤ 170*b - 309*a)
    (hi : 309*a - 170*b ≤ 1672 ∧ 170*b - 309*a ≤ 1672) :
    a = 10 ∧ b = 28 := by omega

theorem brazil (a b : Nat) (total : a + b = 1115)
    (lo : 22194 ≤ 429*a - 1160*b ∨ 22194 ≤ 1160*b - 429*a)
    (hi : 429*a - 1160*b ≤ 22267 ∧ 1160*b - 429*a ≤ 22267) :
    a = 800 ∧ b = 315 := by omega

theorem kidney (a b : Nat) (total : a+b=153) (size : a ≤ 105) :
    48 ≤ b ∧ 27 ≤ b - 21 := by omega
end RepeatedSplit
