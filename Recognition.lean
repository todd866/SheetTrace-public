-- ST-091. Equality of ratios by cross multiplication.
namespace Recognition

structure Group where
  cases : Nat
  controls : Nat
  recognised : Nat
  cases_pos : 0 < cases
  controls_pos : 0 < controls
  known_pos : 0 < recognised
  subset : recognised ≤ cases

def oddsRatio (a b : Group) : Nat × Nat :=
  (a.cases * b.controls, b.cases * a.controls)

def selected (a b : Group) : Nat × Nat :=
  (a.recognised * b.controls, b.recognised * a.controls)

def recognitionRR (a b : Group) : Nat × Nat :=
  (a.recognised * b.cases, b.recognised * a.cases)

theorem factor (a b : Group) :
    (selected a b).1 * ((oddsRatio a b).2 * (recognitionRR a b).2) =
    (selected a b).2 * ((oddsRatio a b).1 * (recognitionRR a b).1) := by
  simp only [selected, oddsRatio, recognitionRR]
  ac_rfl

-- The observed contrast rises exactly when recognition is more frequent in A.
theorem increases (a b : Group) :
    (oddsRatio a b).1 * (selected a b).2 < (selected a b).1 * (oddsRatio a b).2 ↔
    (recognitionRR a b).2 < (recognitionRR a b).1 := by
  have h := Nat.mul_pos a.controls_pos b.controls_pos
  rw [← Nat.mul_lt_mul_left h (b := (recognitionRR a b).2) (c := (recognitionRR a b).1)]
  apply Iff.of_eq; congr 1 <;>
    simp only [selected, oddsRatio, recognitionRR] <;> ac_rfl

#print axioms factor
#print axioms increases
end Recognition
