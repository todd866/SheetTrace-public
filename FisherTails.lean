namespace FisherTails

-- Weights for every allocation of nine positives between groups of 36 and 42.
def choose (n k : Nat) : Nat :=
  ((List.range k).map (fun i => n-i)).prod / ((List.range k).map Nat.succ).prod

def weights : List Nat := (List.range 10).map fun i => choose 36 i * choose 42 (9-i)
def mass (xs : List Nat) := xs.sum

def eitherReject (i : Nat) : Bool :=
  decide (20 * min (mass (weights.take (i+1))) (mass (weights.drop i)) < mass weights)

def twoReject (i : Nat) : Bool :=
  decide (20 * mass (weights.filter (fun w => decide (w ≤ weights[i]!))) < mass weights)

def rejected (rule : Nat → Bool) :=
  mass (((List.range 10).filter rule).map (fun i => weights[i]!))

set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

theorem normalised : mass weights = choose 78 9 := by decide
theorem allocations : (List.range 10).filter eitherReject = [0,1,7,8,9] := by decide
theorem two_allocations : (List.range 10).filter twoReject = [0,1,8,9] := by decide
theorem exceeds_nominal : 20 * rejected eitherReject > mass weights := by decide
theorem below_nominal : 20 * rejected twoReject < mass weights := by decide
end FisherTails
