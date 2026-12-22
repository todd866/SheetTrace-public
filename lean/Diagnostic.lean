import Std

/- Each rate r is represented by odds r/(1-r).
   Let a,b,c,d be true positives, false negatives, false positives,
   true negatives. The odds are a/b, d/c, a/c, d/b respectively.
   Given lower bounds on the first two and upper bounds on the last
   two, cross multiplication forces the following inequality.
   Swapping b and c proves the reverse test. -/
theorem diagnosticBounds (a b c d l m u v p q r s : Nat)
    (hb : 0 < b) (hc : 0 < c)
    (se : l*b ≤ p*a) (sp : m*c ≤ q*d)
    (ppv : r*a ≤ u*c) (npv : s*d ≤ v*b) :
    l*m*r*s ≤ u*v*p*q := by
  have h : (l*m*r*s)*(b*c) ≤ (u*v*p*q)*(b*c) := by
    calc
      _ = (r*s)*((l*b)*(m*c)) := by ac_rfl
      _ ≤ (r*s)*((p*a)*(q*d)) := Nat.mul_le_mul_left _ (Nat.mul_le_mul se sp)
      _ = (p*q)*((r*a)*(s*d)) := by ac_rfl
      _ ≤ (p*q)*((u*c)*(v*b)) := Nat.mul_le_mul_left _ (Nat.mul_le_mul ppv npv)
      _ = _ := by ac_rfl
  exact Nat.le_of_mul_le_mul_right h (Nat.mul_pos hb hc)

-- ST-012, admission ferritin. Upper percentages 50.75 and 65.75,
-- lower percentages 68.465 and 47.885, inclusive of rounding ties.
theorem ferritinExclusion (a b c d : Nat) (hb : 0 < b) (hc : 0 < c)
    (se : 985*a ≤ 1015*b) (sp : 685*d ≤ 1315*c)
    (ppv : 13693*c ≤ 6307*a) (npv : 9577*b ≤ 10423*d) : False := by
  have h := diagnosticBounds a c b d 13693 9577 1015 1315 6307 10423 985 685
    hc hb ppv npv se sp
  exact (by decide : ¬(13693*9577*985*685 ≤ (1015*1315*6307*10423 : Nat))) h
