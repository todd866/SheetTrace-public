import Std
namespace SheetTrace.Validation

-- p and q are actual and predicted positive shares. P and R are precision
-- and recall for that same positive class, F is its F1, E is the error rate.
structure Run where
  p : Rat
  q : Rat
  P : Rat
  R : Rat
  F : Rat
  E : Rat
  valid : 0 ≤ p ∧ 0 ≤ q ∧ 0 ≤ P ∧ P ≤ 1 ∧ 0 < R ∧ R ≤ 1
  tp : q * P = p * R
  harmonic : F * (P + R) = 2 * P * R
  error : E = p * (1 - R) + q * (1 - P)

def total (xs : List Run) (f : Run → Rat) := (xs.map f).sum

theorem mono (xs : List Run) (f g : Run → Rat)
    (h : ∀ x ∈ xs, f x ≤ g x) : total xs f ≤ total xs g := by
  induction xs with
  | nil => simp [total] <;> grind
  | cons x xs ih =>
    have a := h x (by simp)
    have b := ih (by intro z hz; exact h z (by simp [hz]))
    simp only [total,List.map_cons,List.sum_cons] at *
    grind

theorem zeroSum (xs : List Run) : total xs (fun _ => 0) = 0 := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    simp only [total,List.map_cons,List.sum_cons] at *
    grind

theorem member (xs : List Run) (f : Run → Rat)
    (h : ∀ x, 0 ≤ f x) (z : Run) (hz : z ∈ xs) : f z ≤ total xs f := by
  induction xs with
  | nil => simp at hz
  | cons x xs ih =>
    have b := mono xs (fun _ => 0) f (by intro u _; exact h u)
    have c := zeroSum xs
    have a := h x
    simp only [total,List.map_cons,List.sum_cons,List.mem_cons] at *
    grind

def gap (x : Run) := x.P+x.R-2*x.F

theorem identity (x : Run) : gap x * (x.P+x.R) = (x.P-x.R)*(x.P-x.R) := by
  have := x.harmonic
  unfold gap
  grind

theorem gapPos (x : Run) : 0 ≤ gap x := by
  have := x.valid
  have a := identity x
  have h : 0 ≤ (x.P-x.R)*(x.P-x.R) := by
    by_cases hp : x.P ≥ x.R
    · apply Rat.mul_nonneg <;> grind
    · have : 0 ≤ (x.R-x.P)*(x.R-x.P) := by apply Rat.mul_nonneg <;> grind
      grind
  by_cases ok : 0 ≤ gap x
  · exact ok
  have : 0 < (-gap x)*(x.P+x.R) := by apply Rat.mul_pos <;> grind
  grind

-- Totals over ten runs, using outward rounding at four decimal places.
structure Bounds (xs : List Run) : Prop where
  len : xs.length = 10
  err : 7585/10000 ≤ total xs Run.E ∧ total xs Run.E ≤ 7595/10000
  prec : 8875/10000 ≤ total xs (fun x => 1-x.P) ∧ total xs (fun x => 1-x.P) ≤ 8885/10000
  recBounds : 6025/10000 ≤ total xs (fun x => 1-x.R) ∧ total xs (fun x => 1-x.R) ≤ 6035/10000
  gaps : total xs gap ≤ 7/1000

theorem perRun (xs : List Run) (h : Bounds xs) (x : Run) (hx : x ∈ xs) :
    3965/10000 ≤ x.R ∧ 27/100 ≤ x.P := by
  have hr := member xs (fun u => 1-u.R) (by intro u; have := u.valid; grind) x hx
  have hg := member xs gap gapPos x hx
  have a := h.recBounds
  have b := h.gaps
  have v := x.valid
  have c := identity x
  have u : 0 ≤ (7/1000-gap x)*(x.P+x.R) := by apply Rat.mul_nonneg <;> grind
  by_cases k : 27/100 ≤ x.P
  · grind
  have w : 0 < (x.R-x.P-12/100)*(x.R-x.P+12/100) := by apply Rat.mul_pos <;> grind
  grind


def budget (a b : Rat) (x : Run) := a*(1-x.R) + b*(1-x.P)

theorem linear (xs : List Run) (a b : Rat) :
    total xs (budget a b) = a * total xs (fun x => 1-x.R) + b * total xs (fun x => 1-x.P) := by
  induction xs with
  | nil => simp [total] <;> grind
  | cons x xs ih =>
    simp only [total,List.map_cons,List.sum_cons,budget] at *
    grind

theorem minority (xs : List Run) (h : Bounds xs) (pos : ∀ x ∈ xs, x.p ≤ 16/100) : False := by
  have each : ∀ x ∈ xs, x.E ≤ budget (16/100) (16/27) x := by
    intro x hx
    have v := x.valid
    have r := perRun xs h x hx
    have p := pos x hx
    have tp := x.tp
    have e := x.error
    have a : 0 ≤ x.q*(x.P-27/100) := by apply Rat.mul_nonneg <;> grind
    have b : 0 ≤ x.p*(1-x.R) := by apply Rat.mul_nonneg <;> grind
    have c : 0 ≤ (16/100-x.p)*(1-x.R) := by apply Rat.mul_nonneg <;> grind
    have d : 0 ≤ (16/27-x.q)*(1-x.P) := by apply Rat.mul_nonneg <;> grind
    unfold budget
    grind
  have u := mono xs Run.E (budget (16/100) (16/27)) each
  rw [linear] at u
  have := h.err
  have := h.prec
  have := h.recBounds
  grind

theorem majority (xs : List Run) (h : Bounds xs) (pos : ∀ x ∈ xs, x.p ≥ 84/100) : False := by
  have each : ∀ x ∈ xs, budget (84/100) (84/100*3965/10000) x ≤ x.E := by
    intro x hx
    have v := x.valid
    have r := perRun xs h x hx
    have p := pos x hx
    have tp := x.tp
    have e := x.error
    have a : 0 ≤ x.q*(1-x.P) := by apply Rat.mul_nonneg <;> grind
    have b : 0 ≤ x.p*(x.R-3965/10000) := by apply Rat.mul_nonneg <;> grind
    have c : 0 ≤ (x.p-84/100)*(1-x.R) := by apply Rat.mul_nonneg <;> grind
    have d : 0 ≤ (x.q-84/100*3965/10000)*(1-x.P) := by apply Rat.mul_nonneg <;> grind
    unfold budget
    grind
  have u := mono xs (budget (84/100) (84/100*3965/10000)) Run.E each
  rw [linear] at u
  have := h.err
  have := h.prec
  have := h.recBounds
  grind
end SheetTrace.Validation

namespace SheetTrace.Validation

theorem gapSum (xs : List Run) :
    total xs gap = 2 * total xs (fun x => 1-x.F) -
      total xs (fun x => 1-x.P) - total xs (fun x => 1-x.R) := by
  induction xs with
  | nil => simp [total] <;> grind
  | cons x xs ih =>
    simp only [total,List.map_cons,List.sum_cons,gap] at *
    grind

-- Input intervals are sums of deficits over ten runs, expanded by
-- half a unit in the last displayed decimal for each reported mean.
theorem contradiction (xs : List Run) (n : xs.length = 10)
    (e : 7585/10000 ≤ total xs Run.E ∧ total xs Run.E ≤ 7595/10000)
    (p : 8875/10000 ≤ total xs (fun x => 1-x.P) ∧ total xs (fun x => 1-x.P) ≤ 8885/10000)
    (r : 6025/10000 ≤ total xs (fun x => 1-x.R) ∧ total xs (fun x => 1-x.R) ≤ 6035/10000)
    (f : total xs (fun x => 1-x.F) ≤ 7485/10000)
    (prevalence : (∀ x ∈ xs, x.p ≤ 16/100) ∨ (∀ x ∈ xs, x.p ≥ 84/100)) :
    False := by
  have h : Bounds xs := ⟨n,e,p,r,by rw [gapSum]; grind⟩
  exact prevalence.elim (minority xs h) (majority xs h)
end SheetTrace.Validation
