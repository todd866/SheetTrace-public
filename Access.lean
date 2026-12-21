-- ST-096. Counts n, percentage printed in tenths p, denominator d.
-- Allow boundary ties in both directions.
namespace Access

def fits (n p d : Nat) : Prop :=
  (2*p-1)*d ≤ 2000*n ∧ 2000*n ≤ (2*p+1)*d

theorem first (d : Nat) :
    (fits 231 172 d ∧ fits 678 506 d ∧ fits 432 322 d) ↔
      d = 1340 ∨ d = 1341 := by
  unfold fits
  omega

theorem second (d : Nat) :
    (fits 124 134 d ∧ fits 287 311 d ∧ fits 512 555 d) ↔
      d = 922 ∨ d = 923 := by
  unfold fits
  omega

theorem disjointTotals :
    231 + 678 + 432 = 1341 ∧ 124 + 287 + 512 = 923 := by decide

#print axioms first
#print axioms second
end Access
