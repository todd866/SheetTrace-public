namespace CardiacMargins

-- x, y are the numbers without the three-component endpoint, in the
-- history-positive and history-negative arms. The 34 cases per arm
-- include 27 and 21 deaths respectively. Even an upper rounding bound
-- for the composite gives a death OR below 3.01, far below 5.775.
theorem death_bound (x y : Nat) (upper : 200*y ≤ 467*x) :
    100*27*(y+13) < 301*(21*(x+7)) := by omega

theorem no_common_denominators (x y : Nat)
    (composite : 200*y ≤ 467*x)
    (death : 1155*(21*(x+7)) ≤ 200*(27*(y+13))) : False := by
  have := death_bound x y composite
  omega

theorem possible_splits (a b : Nat) (ha : 34 ≤ a) (hb : 34 ≤ b)
    (total : a+b = 69) : (a = 34 ∧ b = 35) ∨ (a = 35 ∧ b = 34) := by omega

theorem above_eighteen (a b : Nat) (ha : 34 ≤ a) (hb : 34 ≤ b)
    (total : a+b = 69) : 18*((564-a)*b) < a*(10017-b) := by
  rcases possible_splits a b ha hb total with ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ <;> decide
end CardiacMargins
