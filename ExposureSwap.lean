-- ST-121. At every ordinal cut the two groups have cumulative scores
-- t and t - b. Swapping the groups changes the sign of b.
namespace ExposureSwap
variable {ι β : Type} [Sub β] [Neg β]

def scores (t : ι → β) (b : β) := (t, fun i => t i - b)

theorem reverse (cancel : ∀ a b : β, a - b - -b = a) (t : ι → β) (b : β) :
    scores (fun i => t i - b) (-b) = (scores t b).swap := by
  unfold scores
  apply Prod.ext
  · rfl
  · funext i
    change t i - b - -b = t i
    exact cancel _ _

-- Any statistic invariant to exchanging rows loses which count is exposed.
theorem ambiguity {α : Type} (stat : List Nat → List Nat → α)
    (symm : ∀ x y, stat x y = stat y x)
    (read : α → Nat)
    (h : ∀ x y, read (stat x y) = x.sum) : False := by
  have a := h [47,18,26,15] [120,39,65,43]
  rw [symm, h] at a
  exact (by decide : ([120,39,65,43] : List Nat).sum ≠ [47,18,26,15].sum) a

#print axioms reverse
#print axioms ambiguity
end ExposureSwap
