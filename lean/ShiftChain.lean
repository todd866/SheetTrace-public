-- For decimal entries scaled to integers, repeated near-translations
-- preserve all row contrasts to within a cumulative error budget.
namespace ShiftChain

theorem accumulate (x : Nat → Int) (step tol : Int) (k : Nat)
    (h : ∀ j < k, -tol ≤ x (j+1) - x j - step ∧ x (j+1) - x j - step ≤ tol)
    :
    -(k:Int)*tol ≤ x k - x 0 - (k:Int)*step ∧
    x k - x 0 - (k:Int)*step ≤ (k:Int)*tol := by
  induction k with
  | zero => simp
  | succ k ih =>
    have hk := h k (by omega)
    have prev := ih (fun j hj => h j (by omega))
    push_cast
    grind

theorem contrast (x y : Nat → Int) (step tol : Int) (k : Nat)
    (hx : ∀ j < k, -tol ≤ x (j+1) - x j - step ∧ x (j+1) - x j - step ≤ tol)
    (hy : ∀ j < k, -tol ≤ y (j+1) - y j - step ∧ y (j+1) - y j - step ≤ tol)
    :
    (x k - y k) - (x 0 - y 0) ≤ 2 * (k:Int) * tol := by
  have a := accumulate x step tol k hx
  have b := accumulate y step tol k hy
  grind

#print axioms contrast
end ShiftChain
