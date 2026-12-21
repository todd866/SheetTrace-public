-- ST-147. The same day translation for all records preserves membership
-- of every event risk set, but can change a fixed numerical cutoff.
namespace TimeOrigin

def atRisk {I : Type} (times : I → Nat) (event person : I) : Prop :=
  times event ≤ times person

theorem riskSet {I : Type} (times : I → Nat) (shift : Nat) (event person : I) :
    atRisk (fun i => times i + shift) event person ↔ atRisk times event person := by
  change times event + shift ≤ times person + shift ↔ times event ≤ times person
  omega

theorem eventTie {I : Type} (times : I → Nat) (shift : Nat) (i j : I) :
    times i + shift = times j + shift ↔ times i = times j := by omega

theorem cutoff (day horizon : Nat) :
    (day ≤ horizon ∧ ¬ (day + 1 ≤ horizon)) ↔ day = horizon := by omega

theorem recalibrate (day horizon : Nat) :
    day + 1 ≤ horizon + 1 ↔ day ≤ horizon := by omega

#print axioms riskSet
#print axioms cutoff
end TimeOrigin
