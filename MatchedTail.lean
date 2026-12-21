-- Count binary strings of length n with strictly fewer than k ones.
-- Split on the first bit. No probability library or floating point needed.
namespace MatchedTail

def below : Nat → Nat → Nat
  | _, 0 => 0
  | 0, _+1 => 1
  | n+1, k+1 => below n (k+1) + below n k

-- m is the smaller discordant count and d the absolute difference.
-- Compare the doubled lower tail exactly with a rational floor.
def check (d m denominator : Nat) : Bool :=
  decide (2^(2*m+d) ≤ denominator * 2 * below (2*m+d) (m+1))

theorem four_rows :
    (List.range 4).all (fun m => check 5 m 16) = true ∧
    (List.range 8).all (fun m => check 6 m 32) = true ∧
    (List.range 3).all (fun m => check 4 m 8) = true ∧
    (List.range 2).all (fun m => check 7 m 64) = true := by
  decide

theorem feasible (a b pp pn np : Nat) (u : pp + pn = a) (v : pp + np = b) :
    min pn np ≤ min a b ∧ pn + np = 2 * min pn np + (max a b - min a b) := by
  omega

#print axioms four_rows
#print axioms feasible
end MatchedTail
