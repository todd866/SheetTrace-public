-- ST-149. Percentages rounded to a tenth of a percent, inclusive endpoints.
namespace FiveEvents

def rounds (k n perMille : Nat) : Prop :=
  (2 * perMille - 1) * n ≤ 2000 * k ∧ 2000 * k ≤ (2 * perMille + 1) * n

theorem high (tp tn : Nat) (s : rounds tp 5 200) (c : rounds tn 415 998) :
    tp = 1 ∧ tn = 414 ∧ tp + (415 - tn) = 2 := by
  unfold rounds at *
  omega

theorem lower (tp tn : Nat) (s : rounds tp 5 800) (c : rounds tn 415 947) :
    tp = 4 ∧ tn = 393 ∧ tp + (415 - tn) = 26 := by
  unfold rounds at *
  omega

#print axioms high
#print axioms lower
end FiveEvents
