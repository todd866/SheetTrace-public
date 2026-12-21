-- The input bits say whether a number meets a fixed threshold.
-- A true clean bit paired with a false raw bit certifies a violation.
namespace NestedCounts

def high (xs : List Bool) := (xs.filter id).length

def violations (xs : List (Bool × Bool)) :=
  (xs.filter fun p => p.1 && !p.2).length

theorem capacity (xs : List (Bool × Bool)) :
    high (xs.map Prod.fst) ≤ high (xs.map Prod.snd) + violations xs := by
  induction xs with
  | nil => simp [high, violations]
  | cons p xs ih =>
    obtain ⟨a,b⟩ := p
    cases a <;> cases b <;> simp [high, violations, List.filter] at * <;> omega

theorem any_pairing (clean raw : List Bool) (xs : List (Bool × Bool))
    (hc : (xs.map Prod.fst).Perm clean) (hr : (xs.map Prod.snd).Perm raw)
    (c : high clean = 6) (r : high raw = 3) : 3 ≤ violations xs := by
  have h := capacity xs
  unfold high at *
  rw [(hc.filter id).length_eq, (hr.filter id).length_eq] at h
  omega

#print axioms any_pairing
end NestedCounts
