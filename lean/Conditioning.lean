namespace Conditioning

-- Cells a,b / c,d. Represent a ratio by its numerator and denominator.
-- For positive margins and N>1 this tuple determines the ordinary OR,
-- the expected count, the observed count and the hypergeometric variance.
def summary (a b c d : Nat) :=
  let n := a+b+c+d
  ((a*d,b*c), ((a+b)*(a+c),n), a,
   (((a+b)*(a+c))*((c+d)*(b+d)), n*n*(n-1)))

theorem transpose (a b c d : Nat) : summary a b c d = summary a c b d := by
  unfold summary
  rw [show a+b+c+d = a+c+b+d by omega, Nat.mul_comm b c,
      Nat.mul_comm (a+b) (a+c), Nat.mul_comm (c+d) (b+d)]

theorem different : 19*99 ≠ 19*130 ∧
    summary 19 111 80 1380 = summary 19 80 111 1380 := by
  exact ⟨by decide, transpose ..⟩

-- Any rule that sees only these statistics must return the same output.
-- An exact answer for the first row risk on both inputs is impossible.
theorem no_reader (read : (Nat × Nat) × (Nat × Nat) × Nat × (Nat × Nat) → Nat × Nat)
    (h : ∀ a b c d : Nat, a > 0 → b > 0 → c > 0 → d > 0 →
      (read (summary a b c d)).2 > 0 ∧
      (read (summary a b c d)).1 * (a+b) = a * (read (summary a b c d)).2) :
    False := by
  have x := h 19 111 80 1380 (by decide) (by decide) (by decide) (by decide)
  have y := h 19 80 111 1380 (by decide) (by decide) (by decide) (by decide)
  rw [← different.2] at y
  omega
#print axioms no_reader
end Conditioning
