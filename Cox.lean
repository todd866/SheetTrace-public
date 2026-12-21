import Std

namespace SheetTrace.Cox

-- Each pair is the exposed and unexposed weight on a common grid.
-- The denominator q is shared across risk sets. Information is scaled by q².
def info (xs : List (Int × Int)) : Int :=
  (xs.map fun x => x.1 * x.2).sum

theorem eventCap (xs : List (Int × Int)) (q : Int)
    (fixed : ∀ x ∈ xs, x.1 + x.2 = q) :
    4 * info xs ≤ (xs.length : Int) * q^2 := by
  induction xs with
  | nil => simp [info]
  | cons x xs ih =>
    have h := ih (fun y hy => fixed y (by simp [hy]))
    have eq := fixed x (by simp)
    have sq : 0 ≤ (x.1 - x.2) * (x.1 - x.2) := by
      rcases Int.le_total x.1 x.2 with hle | hle
      · exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
      · exact Int.mul_nonneg (by omega) (by omega)
    have step : 4 * (x.1 * x.2) ≤ q^2 := by
      rw [← eq]
      grind
    have decomp : info (x :: xs) = x.1 * x.2 + info xs := by simp [info]
    rw [decomp, List.length_cons, Int.natCast_add, Int.natCast_one, Int.add_mul, Int.one_mul]
    omega

end SheetTrace.Cox

namespace SheetTrace.Cox

def exposed (xs : List (Int × Int)) : Int := (xs.map Prod.fst).sum

theorem tangent (xs : List (Int × Int)) (q d a : Int)
    (fixed : ∀ x ∈ xs, x.1 + x.2 = q) :
    d^2 * info xs ≤ d*(d-2*a)*q*exposed xs + xs.length*(a*q)^2 := by
  induction xs with
  | nil => simp [exposed, info]
  | cons x xs ih =>
    have h := ih (fun y hy => fixed y (by simp [hy]))
    have eq : x.2 = q - x.1 := by have := fixed x (by simp); omega
    have sq : 0 ≤ (d*x.1-a*q)*(d*x.1-a*q) := by
      rcases Int.le_total (d*x.1) (a*q) with hle | hle
      · exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
      · exact Int.mul_nonneg (by omega) (by omega)
    have step : d^2*(x.1*x.2) ≤ d*(d-2*a)*q*x.1 + (a*q)^2 := by
      rw [eq]
      grind
    have e : exposed (x :: xs) = x.1 + exposed xs := by simp [exposed]
    have i : info (x :: xs) = x.1 * x.2 + info xs := by simp [info]
    rw [i, e, List.length_cons, Int.natCast_add, Int.natCast_one, Int.add_mul,
        Int.one_mul, Int.mul_add, Int.mul_add (d*(d-2*a)*q)]
    omega

theorem splitCap (xs : List (Int × Int)) (q d a : Int)
    (fixed : ∀ x ∈ xs, x.1 + x.2 = q) (events : (xs.length : Int) = d)
    (score : exposed xs = a*q) :
    d^2 * info xs ≤ d*a*(d-a)*q^2 := by
  have h := tangent xs q d a fixed
  rw [events, score] at h
  exact Int.le_trans h (by apply Int.le_of_eq; grind)

end SheetTrace.Cox
