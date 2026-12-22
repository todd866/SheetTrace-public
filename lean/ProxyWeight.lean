namespace ProxyWeight

-- w = 1/(1/a + 1/b + 1/c + 1/d) for positive cells.
def num (a b c d : Nat) := a*b*c*d
def den (a b c d : Nat) := b*c*d + a*c*d + a*b*d + a*b*c
-- Use exact integer arithmetic on a shared denominator.
def cells : List (Nat × Nat × Nat × Nat) :=
  [(3,14,1,84),(4,109,1,160),(69,63,14,77),(1,18,2,86),(3,105,1,84),(5,49,3,134)]
def weights := cells.map fun (a,b,c,d) => (num a b c d,den a b c d)
def common := (weights.map Prod.snd).prod
def scaled := weights.map fun (n,d) => n*(common/d)
def proxy := scaled[2]! + scaled[5]!

theorem share : 1569*scaled.sum < 2000*proxy ∧
    2000*proxy < 1571*scaled.sum := by decide

-- Even a perfectly reproduced lab row does not specify the two disease counts.
-- With no stipulated relationship, any disease counts within the margins fit.
theorem possible (size lab disease : Nat) (hl : lab ≤ size) (hd : disease ≤ size) :
    ∃ both labOnly diseaseOnly neither : Nat,
      both + labOnly = lab ∧ both + diseaseOnly = disease ∧
      both + labOnly + diseaseOnly + neither = size := by
  exact ⟨min lab disease, lab-disease, disease-lab, size-max lab disease, by omega⟩
end ProxyWeight
