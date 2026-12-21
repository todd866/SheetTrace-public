namespace VisitCounts

-- All visits and subgroup visits are counted in the same units.
def nested (total mild sub positive : Nat) : Prop :=
  positive ≤ sub ∧ positive ≤ mild ∧ sub + mild ≤ total + positive

-- A percentage k in hundredths, allowing ties on either side.
def prints (positive n k : Nat) : Prop :=
  0 < n ∧ (2*k - 1)*n ≤ 20000*positive ∧ 20000*positive ≤ (2*k+1)*n

theorem implied (n : Nat) : prints 130 n 2293 ↔ n = 567 := by
  unfold prints
  omega

theorem ceiling (n : Nat) (h : nested 728 320 n 130) : n ≤ 538 := by
  unfold nested at h
  omega

theorem incompatible (n : Nat) (h : nested 728 320 n 130) :
    ¬ prints 130 n 2293 := by
  rw [implied]
  have := ceiling n h
  omega

theorem gap (n : Nat) (h : prints 130 n 2293) :
    n + 320 = 728 + 130 + 29 := by
  rw [implied] at h
  omega

theorem cancer (n : Nat) (h : prints 16 n 2462) :
    n = 65 ∧ ¬ nested 56 26 n 16 := by
  unfold prints at h
  unfold nested
  omega

theorem noncancer : ¬ nested 672 294 502 114 := by
  unfold nested
  omega

theorem reversal : 130*907 > 254*437 ∧ 130*907 < 254*567 := by decide
#print axioms incompatible
end VisitCounts
