import Std

namespace SheetTrace

-- A measurement preserves a chosen action on the states of interest exactly
-- when every pair it merges has the same action. A default handles unused values.
theorem decisionFactors {State Measurement Action : Type}
    (measure : State → Measurement) (best : State → Action) (fallback : Action) :
    (∃ rule : Measurement → Action, ∀ s, rule (measure s) = best s) ↔
      (∀ s t, measure s = measure t → best s = best t) := by
  classical
  constructor
  · rintro ⟨rule, ok⟩ s t eq
    rw [← ok s, ← ok t, eq]
  · intro same
    let rule := fun y => if h : ∃ s, measure s = y then best (Classical.choose h) else fallback
    refine ⟨rule, ?_⟩
    intro s
    have h : ∃ t, measure t = measure s := ⟨s, rfl⟩
    simp only [rule, dite_eq_left h]
    exact same _ _ (Classical.choose_spec h)

-- The treated favourable counts in a hypothetical subgroup and its complement.
-- The comparator split (81/101, 322/404) is identical in both constructions.
def compatible (x y : Nat) : Prop :=
  x ≤ 114 ∧ y ≤ 456 ∧ x+y = 463 ∧ 114+456 = 570 ∧
  81 ≤ 101 ∧ 322 ≤ 404 ∧ 81+322 = 403 ∧ 101+404 = 505

theorem oppositeContrasts :
    compatible 96 367 ∧ compatible 86 377 ∧
    96*101 > 81*114 ∧ 86*101 < 81*114 := by
  unfold compatible
  decide

-- Even with the subgroup denominators and comparator cells given, the treated
-- total cannot determine the sign of the subgroup's observed rate difference.
theorem signNotIdentified :
    ¬ ∃ rule : Nat → Bool, ∀ x y, compatible x y →
      rule (x+y) = decide (x*101 > 81*114) := by
  rintro ⟨rule, correct⟩
  have h := correct 96 367 oppositeContrasts.1
  have k := correct 86 377 oppositeContrasts.2.1
  change rule 463 = true at h
  change rule 463 = false at k
  simp [h] at k

end SheetTrace

namespace SheetTrace.Rapid

-- x and y count primary events among six and five people removed.
-- Only the two subgroup interpretations in ST-013 are considered.
theorem literalLower (x y : Nat) (hx : x ≤ 6) (hy : y ≤ 5) :
    (14-x)*120 < (26-y)*107 := by omega

theorem swappedBothSigns :
    (23-6)*107 < (26-0)*109 ∧ (23-0)*107 > (26-5)*109 := by decide

-- No deaths in the therapeutic Brazil arm, four in the prophylactic arm.
theorem deathOrder (z : Nat) (hz : z ≤ 4) :
    2*120 < (9-z)*107 ∧ 2*107 < (9-z)*109 := by omega

end SheetTrace.Rapid

namespace SheetTrace.Prone

-- Conditional on intubation being a subset of the trial's ventilation endpoint.
theorem excess (a b : Nat) (ha : a ≤ 6) (hb : b ≤ 5) :
    12 ≤ 18 - a ∧ 12 ≤ 17 - b ∧ 24 ≤ 35 - (a+b) := by omega

-- Even the direction of the trial's crude intubation contrast is unidentified
-- from these two upper bounds alone. Both witnesses use positive counts.
theorem bothDirections :
    ∃ a b c d : Nat, a ≤ 6 ∧ b ≤ 5 ∧ c ≤ 6 ∧ d ≤ 5 ∧
      a*122 < b*126 ∧ c*122 > d*126 := by
  exact ⟨1, 5, 6, 1, by decide⟩

end SheetTrace.Prone

namespace SheetTrace.Lsalt

-- Rounding to 90.3 percent requires 0.9025 ≤ 27/n ≤ 0.9035.
theorem noDenominator (n : Nat) :
    ¬ (9025*n ≤ 270000 ∧ 270000 ≤ 9035*n) := by omega

-- Frequencies for days 0, 9, 22, 28 and 0, 3, 4, 23, 28 respectively.
def feasible (p t : Nat) : Prop :=
  (∃ a b c d : Nat, a ≤ 2 ∧ b ≤ 8 ∧ c ≤ 2 ∧ d ≤ 19 ∧
    a+b+c+d = 18 ∧ 9*b+22*c+28*d = p) ∧
  (∃ a b c d e : Nat, a ≤ 1 ∧ b ≤ 1 ∧ c ≤ 1 ∧ d ≤ 16 ∧ e ≤ 11 ∧
    a+b+c+d+e = 10 ∧ 3*b+4*c+23*d+28*e = t)

theorem subsetContrast :
    feasible 322 246 ∧ feasible 504 168 ∧
    246*18 > 322*10 ∧ 168*18 < 504*10 := by
  exact ⟨⟨⟨2,6,2,8,by decide⟩,⟨0,0,1,2,7,by decide⟩⟩,
         ⟨⟨0,0,0,18,by decide⟩,⟨1,1,1,7,0,by decide⟩⟩,by decide⟩

end SheetTrace.Lsalt

namespace SheetTrace.Severity

-- If the three displayed age means are rounded to hundredths, even their
-- lower endpoints give a total above the overall upper endpoint (milli-years).
theorem ageConflict (a b c overall : Nat)
    (ha : 43015 ≤ a) (hb : 44265 ≤ b) (hc : 52665 ≤ c) (ho : overall ≤ 43925) :
    180 * overall < 81*a + 60*b + 39*c := by omega

-- Counts in the CRP row, ordered TP, FN, TN, FP. Identical four rates
-- can coexist with different denominators.
theorem scaledRates :
    12*39 = 36*13 ∧ 33*141 = 99*47 ∧
    12*(36+42) = 36*(12+14) ∧ 33*(99+3) = 99*(33+1) := by decide

end SheetTrace.Severity

namespace SheetTrace.Reporting

-- Same count pair, opposite rankings of the fraction of opportunities reported.
theorem countsDoNotRank :
    ¬ ∃ rank : Nat → Nat → Bool, ∀ a b m n : Nat,
      0 < a → 0 < b → a ≤ m → b ≤ n → rank a b = decide (a*n > b*m) := by
  rintro ⟨rank, ok⟩
  have x := ok 20 30 25 100 (by decide) (by decide) (by decide) (by decide)
  have y := ok 20 30 100 40 (by decide) (by decide) (by decide) (by decide)
  change rank 20 30 = true at x
  change rank 20 30 = false at y
  simp [x] at y

end SheetTrace.Reporting

namespace SheetTrace.Ventilation

-- All examples have a single intubation, between the two later P/F readings.
-- Hold admission, diagnosis and discharge status fixed.
def summaryPF (before after : Nat) := (200, 160, min before after, true, true)

theorem minimumCannotDateNadir :
    ¬ ∃ infer : (Nat × Nat × Nat × Bool × Bool) → Bool,
      ∀ before after : Nat, 0 < before → 0 < after →
        before < 160 → after < 160 → before ≠ after →
        infer (summaryPF before after) = decide (before < after) := by
  rintro ⟨infer, ok⟩
  have x := ok 70 130 (by decide) (by decide) (by decide) (by decide) (by decide)
  have y := ok 130 70 (by decide) (by decide) (by decide) (by decide) (by decide)
  change infer (200, 160, 70, true, true) = true at x
  change infer (200, 160, 70, true, true) = false at y
  simp [x] at y

end SheetTrace.Ventilation

namespace SheetTrace.Discharge

-- At a fixed 1% baseline event risk, with event weights equal, multiplying
-- 0.39 * 0.01 > 1.04 * after / 1827 by 10000 * 1827 gives this comparison.
def favourable (after : Nat) := decide (39 * 1827 > 10400 * after)

-- Keep even the trial-day event counts identical. Vary only the discharge day.
def postCount (d : Nat) :=
  (if d < 3 then 3 else 0) + (if d < 8 then 6 else 0) + (if d < 20 then 3 else 0)

theorem datedCountsDoNotDetermineSign :
    ¬ ∃ classify : Nat × Nat × Nat → Bool, ∀ d : Nat, 5 ≤ d → d ≤ 10 →
      classify (3, 6, 3) = favourable (postCount d) := by
  rintro ⟨classify, ok⟩
  have a := ok 10 (by decide) (by decide)
  have b := ok 5 (by decide) (by decide)
  change classify (3, 6, 3) = true at a
  change classify (3, 6, 3) = false at b
  simp [a] at b

theorem earlyBound (earlyHigh earlyLow : Nat)
    (total : earlyHigh + earlyLow = 11) (low : earlyLow ≤ 3) :
    8 ≤ earlyHigh ∧ earlyHigh ≤ 11 := by omega

end SheetTrace.Discharge

namespace SheetTrace.Tests

-- A fixed deterministic rejection rule is itself a one-bit statistic.
theorem oneBit {X : Type} (reject : X → Bool) :
    ∃ encode : X → Bool, ∃ read : Bool → Bool, ∀ x, read (encode x) = reject x :=
  ⟨reject, id, fun _ => rfl⟩

-- A common record suffices exactly when all the tests agree on every pair it merges.
theorem family {X Q M : Type} (record : X → M) (test : Q → X → Bool) :
    (∀ q, ∃ read : M → Bool, ∀ x, read (record x) = test q x) ↔
    (∀ x y, record x = record y → ∀ q, test q x = test q y) := by
  constructor
  · intro all x y h q
    exact (SheetTrace.decisionFactors record (test q) false).mp (all q) x y h
  · intro same q
    exact (SheetTrace.decisionFactors record (test q) false).mpr
      (fun x y h => same x y h q)

-- If any coordinate may be queried later, exact answers recover the entire vector.
theorem recoverBits {I M : Type} (record : (I → Bool) → M)
    (ok : ∀ i : I, ∃ read : M → Bool, ∀ x, read (record x) = x i) :
    ∃ recover : M → I → Bool, ∀ x, recover (record x) = x := by
  classical
  refine ⟨fun m i => Classical.choose (ok i) m, ?_⟩
  intro x
  funext i
  exact Classical.choose_spec (ok i) x

-- More downstream computation cannot distinguish inputs with identical records.
theorem collision {X M Y : Type} (record : X → M) (ai : M → Y)
    (x y : X) (same : record x = record y) : ai (record x) = ai (record y) :=
  congrArg ai same

end SheetTrace.Tests

namespace SheetTrace.Tests

-- Finite populations represented as lists with repetitions. Permutation of
-- measured values preserves the number of rejections of every fixed test.
theorem equalMeasuredLaw {X M : Type} (m : X → M) (reject : M → Bool)
    (a b : List X) (same : (a.map m).Perm (b.map m)) :
    ((a.map m).filter reject).length = ((b.map m).filter reject).length :=
  (same.filter reject).length_eq

end SheetTrace.Tests

namespace SheetTrace.Diary

-- After clearing denominators in Welch's formula with 10 and 11 people.
-- a and b are the two variance contributions scaled to a common integer unit.
theorem welchBound (a b : Int) :
    90 * ((a+b)*(a+b)) ≤ 19 * (10*(a*a)+9*(b*b)) := by
  have h : 0 ≤ (10*a-9*b)*(10*a-9*b) := by
    by_cases pos : 0 ≤ 10*a-9*b
    · exact Int.mul_nonneg pos pos
    · have neg : 0 ≤ -(10*a-9*b) := by omega
      have hh := Int.mul_nonneg neg neg
      grind
  grind
end SheetTrace.Diary

namespace SheetTrace.Stroke

-- Cross-products for one event term after scaling both non-reference hazards.
-- a is event weight, b total non-reference risk, r reference risk.
theorem rising (a b r c : Nat) (ha : 0 < a) (hr : 0 < r) (hc : 1 < c) :
    a * (r + c*b) < c*a * (r + b) := by
  have h := Nat.mul_lt_mul_of_pos_right hc (Nat.mul_pos ha hr)
  grind

theorem flat (a b c : Nat) : a * (0 + c*b) = c*a * (0 + b) := by
  grind

end SheetTrace.Stroke

namespace SheetTrace.Duration

-- A hypothetical population of 365 units under two alternative assignments.
-- Joint duration cells are both, drug only, placebo only, neither.
-- x of six long-placebo events occur in the shared cell.
def feasible (both drug placebo neither x : Nat) : Prop :=
  both + drug + placebo + neither = 365 ∧
  both + drug = 348 ∧ both + placebo = 345 ∧
  x ≤ both ∧ x ≤ 6 ∧ 6 - x ≤ placebo ∧
  4 ≤ placebo + neither ∧ 2 ≤ drug + neither

theorem bounds (b d p n x : Nat) (h : feasible b d p n x) :
    328 ≤ b ∧ b ≤ 345 ∧ x * 328 ≤ 6 * b := by
  unfold feasible at h
  omega

theorem endpoints : feasible 328 20 17 0 0 ∧ feasible 328 20 17 0 6 := by
  unfold feasible
  decide

-- The three entries encode adverse counts in both arms and the restricted arm.
theorem lostEvents : 365-348 = 17 ∧ 365-345 = 20 ∧
    (365-361)-(348-348) = 4 ∧ (365-357)-(345-339) = 2 := by decide

end SheetTrace.Duration

example : SheetTrace.Duration.feasible 339 9 6 11 0 := by
  unfold SheetTrace.Duration.feasible
  decide

namespace SheetTrace.Profiles

-- A fixed binary prediction pays one of the two class counts as errors.
def errors (predictCritical : Bool) (severe critical : Nat) :=
  if predictCritical then severe else critical

-- Five mixed profiles. Each prediction may be chosen independently.
theorem unavoidable (a b c d e : Bool) :
    5 ≤ errors a 1 3 + errors b 1 3 + errors c 1 3 +
        errors d 4 1 + errors e 1 2 := by
  unfold errors
  split <;> split <;> split <;> split <;> split <;> decide

-- Count rows without a training twin, in units of 1/10000 expected rows.
-- Under independent ten-fold assignments all m-1 companions must land
-- in the test row's fold. There are 6 triples, 12 quadruples and 6 quintuples.
theorem unseen : 6*3*100 + 12*4*10 + 6*5*1 = 2310 := by decide

end SheetTrace.Profiles

namespace SheetTrace.Comparators

-- An opposite-treatment record in a fine cell remains one after coarsening.
def supported {Record Key : Type} (records : List Record) (measure : Record → Key)
    (treated : Record → Bool) (r : Record) : Prop :=
  ∃ s ∈ records, measure s = measure r ∧ treated s ≠ treated r

theorem refinement {Record Fine Coarse : Type} (records : List Record)
    (measure : Record → Fine) (merge : Fine → Coarse)
    (treated : Record → Bool) (r : Record) :
    supported records measure treated r →
      supported records (merge ∘ measure) treated r := by
  rintro ⟨s, member, same, other⟩
  exact ⟨s, member, congrArg merge same, other⟩

end SheetTrace.Comparators

namespace SheetTrace.Troponin

-- A displayed sensitivity of 99.0% to one decimal place.
def roundsTo99 (hits total : Nat) : Prop :=
  1979 * total ≤ 2000 * hits ∧ 2000 * hits < 1981 * total

theorem impossibleSensitivity (hits n : Nat) (pos : 0 < n) (small : n ≤ 88) :
    ¬ roundsTo99 hits n := by
  unfold roundsTo99
  by_cases h : hits < n <;> omega

-- Possible respiratory failure counts when keeping one of each paired record.
theorem direction (male : Nat) (h : 37 ≤ male ∧ male ≤ 38) :
    male * 220 < 58 * 194 := by omega

end SheetTrace.Troponin

namespace SheetTrace.Falsification

-- A fixed rejection region always admits a one-bit readout.
theorem oneBit {X : Type} (reject : X → Prop) :
    ∃ bit : X → Bool, ∀ x, bit x = true ↔ reject x := by
  classical
  exact ⟨fun x => decide (reject x), fun x => by simp⟩

-- If future tests can query every coordinate, a common summary preserving
-- all their verdicts must distinguish every input, even for infinite I.
theorem allCoordinates {I M : Type} (summary : (I → Bool) → M)
    (readout : I → M → Bool)
    (exactRead : ∀ i x, readout i (summary x) = x i) :
    Function.Injective summary := by
  intro x y h
  funext i
  rw [← exactRead i x, ← exactRead i y, h]

-- The displayed Perepu comparison and the source point in opposite directions.
theorem perepu : 13 * 86 > 2 * 87 ∧ 13 * 86 < 18 * 87 := by decide

end SheetTrace.Falsification

namespace SheetTrace.Ventilation

-- Nearest whole percentage, ties upward. These are constraints on possible
-- counts, conditional on the denominators, not a recovery of the source data.
def roundsTo (events total percent : Nat) : Prop :=
  (2 * percent - 1) * total ≤ 200 * events ∧ 200 * events < (2 * percent + 1) * total

theorem printedGroups (x y : Nat) :
    (roundsTo x 192 27 ∧ roundsTo y 81 56) ↔
    ((x = 51 ∨ x = 52) ∧ y = 45) := by
  unfold roundsTo
  omega

theorem matchedGroups (x y : Nat) :
    (roundsTo x 81 27 ∧ roundsTo y 81 56) ↔ (x = 22 ∧ y = 45) := by
  unfold roundsTo
  omega

end SheetTrace.Ventilation

namespace SheetTrace.TrialReports

-- A nested report adds no members to its parent population.
theorem removeNested {Person : Type} (parent nested other : Person → Prop)
    (included : ∀ p, nested p → parent p) (p : Person) :
    (parent p ∨ nested p ∨ other p) ↔ (parent p ∨ other p) := by
  constructor
  · rintro (h | h | h)
    · exact Or.inl h
    · exact Or.inl (included p h)
    · exact Or.inr h
  · rintro (h | h)
    · exact Or.inl h
    · exact Or.inr (Or.inr h)

-- If the removed rows represent no new people, these nominal row sums
-- bound the number of distinct participants. Further overlap is possible.
theorem pengBounds (intubation mortality : Nat)
    (hi : intubation + 430 + 400 ≤ 3263) (hm : mortality + 430 + 400 ≤ 3223) :
    intubation ≤ 2433 ∧ mortality ≤ 2393 := by omega

end SheetTrace.TrialReports

namespace SheetTrace.CTScore
-- Literal transcription of Table 3. No inference about patient scores.
def assigned (n : Nat) : Prop := n < 8 ∨ (9 ≤ n ∧ n ≤ 15) ∨ 15 < n

theorem missingScore (n : Nat) : ¬ assigned n ↔ n = 8 := by
  unfold assigned
  omega

-- Five possible single-lobe scores, all away from boundary percentages.
theorem attainable : 1 + 1 + 2 + 2 + 2 = 8 := by decide
end SheetTrace.CTScore

namespace SheetTrace.ProfileOverlap
-- Conditional on perfect separation by training membership, a score of one
-- for seen profiles and zero otherwise ranks every case above every control.
theorem membershipRanking {X : Type} (seen death : X → Bool)
    (test : X → Prop) (agrees : ∀ x, test x → seen x = death x)
    (a b : X) (ha : test a) (hb : test b) (da : death a = true) (db : death b = false) :
    (seen b).toNat < (seen a).toNat := by
  rw [agrees a ha, agrees b hb, da, db]
  decide
end SheetTrace.ProfileOverlap

namespace SheetTrace

-- Each individual challenge returns one bit. If a common record can answer
-- every coordinate challenge, it must distinguish every possible bit vector.
theorem allChallenges {I Record : Type} (record : (I → Bool) → Record)
    (answer : Record → I → Bool)
    (correct : ∀ x i, answer (record x) i = x i) :
    ∀ x y, record x = record y → x = y := by
  intro x y h
  funext i
  rw [← correct x i, ← correct y i, h]

end SheetTrace

namespace SheetTrace.Cabins

-- Observed treatment events in C and control events in B, followed by
-- the two *unobserved* counts under the reverse assignment.
structure Schedule where
  treatC : Nat
  controlB : Nat
  treatB : Nat
  controlC : Nat

def observed (s : Schedule) := (s.treatC, s.controlB)
def fewerUnderTreatment (s : Schedule) : Bool :=
  decide (s.treatC + s.treatB < s.controlB + s.controlC)

-- Each potential count is feasible in a cabin of size 204.
-- The two schedules give the same realized table and opposite total effects.
theorem signUnknown :
    ¬ ∃ rule : Nat × Nat → Bool, ∀ s : Schedule,
      observed s = (5,16) → s.treatB ≤ 204 → s.controlC ≤ 204 →
      rule (observed s) = fewerUnderTreatment s := by
  rintro ⟨rule,h⟩
  have a := h ⟨5,16,16,10⟩ rfl (by decide) (by decide)
  have b := h ⟨5,16,21,5⟩ rfl (by decide) (by decide)
  change rule (5,16) = true at a
  change rule (5,16) = false at b
  simp [a] at b

-- Equal denominators. Under a sharp null, exchanging labels can only
-- reverse the sign of the numerator of the risk difference.
theorem sameMagnitude (b c : Int) : (b-c)*(b-c) = (c-b)*(c-b) := by
  grind

end SheetTrace.Cabins

namespace SheetTrace.Overlap

-- Partition one source population by membership in two analysis sets.
theorem minimumShared (leftOnly rightOnly shared neither population : Nat)
    (all : leftOnly + rightOnly + shared + neither = population) :
    (leftOnly + shared) + (rightOnly + shared) - population ≤ shared := by
  omega

-- ST-037. The two sets are drawn from a single 240-person randomisation.
theorem hospitalStay (leftOnly rightOnly shared neither : Nat)
    (all : leftOnly + rightOnly + shared + neither = 240)
    (main : leftOnly + shared = 237)
    (follow : rightOnly + shared = 144) :
    141 ≤ shared ∧ shared ≤ 144 := by
  have bound := minimumShared _ _ _ _ _ all
  omega

end SheetTrace.Overlap

namespace SheetTrace.Scale

-- For centered observations, adding the squared difference gives twice
-- the sum of the component squares. Division by a shared positive
-- variance denominator preserves the inequality.
theorem observation (x y : Rat) :
    (x+y)*(x+y) + (x-y)*(x-y) = 2*(x*x+y*y) := by grind

-- In thousandths of a score unit, outward bounds for the component
-- SDs are 5195 and 7605, while the total SD is at least 13095.
theorem impossible (x y s : Rat)
    (hx : 0 ≤ x ∧ x ≤ 5195) (hy : 0 ≤ y ∧ y ≤ 7605)
    (hs : 13095 ≤ s) (necessary : s*s ≤ 2*(x*x+y*y)) : False := by
  have a : 0 ≤ (5195-x)*(5195+x) := by apply Rat.mul_nonneg <;> grind
  have b : 0 ≤ (7605-y)*(7605+y) := by apply Rat.mul_nonneg <;> grind
  have c : 0 ≤ (s-13095)*(s+13095) := by apply Rat.mul_nonneg <;> grind
  grind

end SheetTrace.Scale

namespace SheetTrace.Scale

def ss (rows : List (Rat × Rat)) (f : Rat → Rat → Rat) :=
  (rows.map fun r => f r.1 r.2 * f r.1 r.2).sum

theorem sumSquares (rows : List (Rat × Rat)) :
    ss rows (fun x y => x+y) ≤
      2*(ss rows (fun x _ => x) + ss rows (fun _ y => y)) := by
  induction rows with
  | nil => simp [ss] <;> grind
  | cons r rs ih =>
    have eq := observation r.1 r.2
    have nn : 0 ≤ (r.1-r.2)*(r.1-r.2) := by
      by_cases h : r.2 ≤ r.1
      · apply Rat.mul_nonneg <;> grind
      · have : 0 ≤ (r.2-r.1)*(r.2-r.1) := by apply Rat.mul_nonneg <;> grind
        grind
    simp only [ss,List.map_cons,List.sum_cons] at *
    grind
end SheetTrace.Scale

namespace SheetTrace.Barcelona

-- If controls can only be excluded, an increased control count is impossible.
-- Allow a flow into the later control category and bound it from below.
theorem minimumInflow (retained excluded incoming : Nat)
    (old : retained + excluded = 379) (new : retained + incoming = 391) :
    12 ≤ incoming := by omega

-- For an arm with b events among m controls, replacing m by m+b
-- multiplies the crude risk ratio by 1+b/m. Cross-multiplied form.
theorem ratioChange (a n b m : Nat) :
    (a*(m+b))*(n*b*m) = (a*m)*(n*b)*(m+b) := by grind

end SheetTrace.Barcelona

namespace SheetTrace.Projection

-- A binary verdict always has a one-bit representation (itself).
-- When does a specified observation retain enough to recover that verdict?
theorem recoverable {X Y : Type} (observe : X → Y) (reject : X → Prop) :
    (∃ rule : Y → Prop, ∀ x, rule (observe x) ↔ reject x) ↔
    (∀ x y, observe x = observe y → (reject x ↔ reject y)) := by
  constructor
  · rintro ⟨rule, h⟩ x y eq
    rw [← h x, ← h y, eq]
  · intro h
    refine ⟨fun z => ∃ x, observe x = z ∧ reject x, ?_⟩
    intro y
    constructor
    · rintro ⟨x, eq, hx⟩
      exact (h x y eq).mp hx
    · exact fun hy => ⟨y, rfl, hy⟩

-- ST-043. Additional deaths among people without reported outcomes.
abbrev Completion := Fin 15 × Fin 14

def lowerRisk (c : Completion) : Prop :=
  (16 + c.1.val) * 77 < (26 + c.2.val) * 75

theorem unresolved :
    ¬ ∃ rule : Unit → Prop, ∀ c : Completion, rule () ↔ lowerRisk c := by
  rintro ⟨rule, h⟩
  have yes : lowerRisk (0, 13) := by unfold lowerRisk; decide
  have no : ¬ lowerRisk (14, 0) := by unfold lowerRisk; decide
  exact no ((h (14, 0)).mp ((h (0, 13)).mpr yes))

end SheetTrace.Projection

namespace SheetTrace.Projection

-- Separate readers see only the extra death count in their own arm.
-- Reports are simultaneous, deterministic and must work for every completion.
def leftCode (x : Fin 15) : Fin 6 := ⟨x.val - 9, by omega⟩
def rightCode (y : Fin 14) : Fin 6 := ⟨min y.val 5, by omega⟩

theorem sixSuffice (x : Fin 15) (y : Fin 14) :
    (leftCode x).val ≤ (rightCode y).val ↔ lowerRisk (x,y) := by
  simp only [leftCode, rightCode, lowerRisk]
  omega

-- The diagonal (9+i,i) and the cells just below it force six distinct
-- messages on each side, whatever types the two readers use.
theorem sixNecessary {A B : Type} (left : Fin 15 → A) (right : Fin 14 → B)
    (read : A → B → Prop)
    (ok : ∀ x y, read (left x) (right y) ↔ lowerRisk (x,y)) :
    ∀ i j : Fin 6, i.val < j.val →
      left ⟨9+i.val, by omega⟩ ≠ left ⟨9+j.val, by omega⟩ ∧
      right ⟨i.val, by omega⟩ ≠ right ⟨j.val, by omega⟩ := by
  intro i j h
  let a : Fin 15 := ⟨9+i.val, by omega⟩
  let b : Fin 15 := ⟨9+j.val, by omega⟩
  let c : Fin 14 := ⟨i.val, by omega⟩
  let d : Fin 14 := ⟨j.val, by omega⟩
  have ac := (ok a c).mpr (by simp only [lowerRisk,a,c]; omega)
  have bd := (ok b d).mpr (by simp only [lowerRisk,b,d]; omega)
  have bc : ¬ read (left b) (right c) := by
    rw [ok]; simp only [lowerRisk,b,c]; omega
  change left a ≠ left b ∧ right c ≠ right d
  constructor
  · intro eq; rw [eq] at ac; exact bc ac
  · intro eq; rw [← eq] at bd; exact bc bd

-- Even fixing the total number of deaths does not recover their direction.
theorem sameTotal :
    (10:Nat) + 0 = 9 + 1 ∧ ¬ lowerRisk (10,0) ∧ lowerRisk (9,1) := by
  unfold lowerRisk
  decide

end SheetTrace.Projection

namespace SheetTrace.Projection

-- Exactly which pooled missing-death totals still permit opposite answers?
def ambiguous (t : Nat) : Prop :=
  ∃ x u : Fin 15, ∃ y v : Fin 14,
    x.val + y.val = t ∧ u.val + v.val = t ∧
    lowerRisk (x,y) ∧ ¬ lowerRisk (u,v)

theorem ambiguityWindow (t : Nat) : ambiguous t ↔ 10 ≤ t ∧ t ≤ 18 := by
  constructor
  · rintro ⟨x,u,y,v,h₁,h₂,yes,no⟩
    simp only [lowerRisk] at no
    omega
  · intro bounds
    refine ⟨⟨9,by decide⟩, ⟨min t 14,by omega⟩, ⟨t-9,by omega⟩,
            ⟨t-min t 14,by omega⟩, ?_⟩
    simp only [lowerRisk]
    omega

end SheetTrace.Projection

namespace SheetTrace.EventInformation

-- Four times the information from a binary risk set is at most one.
-- p is its fitted, risk-weighted proportion. This is the algebraic
-- step only. Model choice and numerical tail probabilities are external.
theorem single (p : Rat) : 4 * (p * (1-p)) ≤ 1 := by
  have h : 0 ≤ (2*p-1)*(2*p-1) := by
    by_cases a : 1 ≤ 2*p
    · apply Rat.mul_nonneg <;> grind
    · have : 0 ≤ (1-2*p)*(1-2*p) := by apply Rat.mul_nonneg <;> grind
      grind
  grind

theorem total (ps : List Rat) :
    4 * (ps.map (fun p => p * (1-p))).sum ≤ (ps.length : Rat) := by
  induction ps with
  | nil => simp
  | cons p ps ih =>
    have h := single p
    simp only [List.map_cons,List.sum_cons,List.length_cons]
    grind

end SheetTrace.EventInformation

namespace SheetTrace.Cardiac

-- For a/b rounded to three decimal places, permit both half-unit ties.
def fits (a b target : Nat) : Bool :=
  decide (0 < b ∧ (2*target-1)*b ≤ 2000*a ∧ 2000*a ≤ (2*target+1)*b)

-- i of 43 discharges are in the first group; deaths fill the remaining cells.
def possible (n m target : Nat) : Bool :=
  (List.range 44).any fun i =>
    let j := 43-i
    let a := (n-i)*j
    let b := (m-j)*i
    i < n && j < m && (fits a b target || fits b a target)

theorem sexMargins : possible 351 149 618 = false := by decide
theorem severityMargins : possible 467 33 2621 = false := by decide

end SheetTrace.Cardiac

namespace SheetTrace.EventInformation
-- In ordinary logistic regression with an intercept the information
-- after nuisance adjustment cannot exceed the weighted residual sum
-- for the constant prediction 1/2 of a zero-one predictor.
theorem centeredBinary (ps : List Rat) (info : Rat)
    (residual : 4*info ≤ (ps.map (fun p => p*(1-p))).sum) :
    16*info ≤ (ps.length : Rat) := by
  have h := total ps
  grind
end SheetTrace.EventInformation

namespace SheetTrace.Projection

-- The pooled total is available to the decoder. If it is also available
-- to the arm before answering, one threshold question suffices.
theorem afterTotal (x : Fin 15) (y : Fin 14) :
    2*x.val ≤ (x.val+y.val)+9 ↔ lowerRisk (x,y) := by
  simp only [lowerRisk]
  omega

theorem fixedWithTotal {A : Type} (send : Fin 15 → A)
    (read : Nat → A → Prop)
    (ok : ∀ x y, read (x.val+y.val) (send x) ↔ lowerRisk (x,y)) :
    ∀ i j : Fin 6, i.val < j.val →
      send ⟨9+i.val, by omega⟩ ≠ send ⟨9+j.val, by omega⟩ := by
  intro i j h
  let a : Fin 15 := ⟨9+i.val, by omega⟩
  let b : Fin 15 := ⟨9+j.val, by omega⟩
  let c : Fin 14 := ⟨j.val-1+(j.val-i.val), by omega⟩
  let d : Fin 14 := ⟨j.val-1, by omega⟩
  have same : a.val+c.val = b.val+d.val := by simp only [a,b,c,d]; omega
  have yes := (ok a c).mpr (by simp only [lowerRisk,a,c]; omega)
  have no : ¬ lowerRisk (b,d) := by simp only [lowerRisk,b,d]; omega
  change send a ≠ send b
  intro eq
  rw [same,eq] at yes
  exact no ((ok b d).mp yes)

theorem fixedEnough (x : Fin 15) (y : Fin 14) :
    (leftCode x).val = 0 ∨ 2*((leftCode x).val+9) ≤ x.val+y.val+9 ↔
      lowerRisk (x,y) := by
  simp only [leftCode, lowerRisk]
  omega

end SheetTrace.Projection

namespace SheetTrace.Ventilation

-- ST-055. d and s count deaths and survivors common to both analyses.
def feasible (d s : Nat) : Prop :=
  d ≤ 214 ∧ s ≤ 520 ∧ 1559 - (d+s) ≤ 1102

theorem limits (d s : Nat) (h : feasible d s) :
    457 ≤ d+s ∧ d+s ≤ 734 ∧
    227*(1559-(d+s)) ≤ 1102*(441-d) ∧
    1039*(441-d) ≤ 441*(1559-(d+s)) := by
  unfold feasible at h
  omega

theorem endpoints :
    (feasible 214 243 ∧ feasible 0 520 ∧ feasible 214 520) ∧
    (441-214)*1102 = 227*(1559-(214+243)) ∧
    (441-0)*1039 = 441*(1559-(0+520)) := by
  unfold feasible
  decide

end SheetTrace.Ventilation

namespace SheetTrace.Scan

-- Among 200 initially abnormal scans, 123 remain abnormal, 33 resolve,
-- 44 lack follow-up. The other 125 were initially normal.
def improved (persist incident : Nat) : Prop := 123 + persist + incident < 200

theorem threshold (persist incident : Nat) :
    improved persist incident ↔ persist + incident ≤ 76 := by
  unfold improved
  omega

-- Even all 44 outstanding results from the initially abnormal stratum
-- cannot settle direction alone. The initially normal stratum can sometimes do so.
theorem unresolved (persist : Nat) (h : persist ≤ 44) :
    improved persist 0 ∧ ¬ improved persist 125 := by
  unfold improved
  omega

theorem needBoth (incident : Nat) :
    (∃ a b : Nat, a ≤ 44 ∧ b ≤ 44 ∧ improved a incident ∧ ¬ improved b incident)
      ↔ 33 ≤ incident ∧ incident ≤ 76 := by
  constructor
  · rintro ⟨a,b,ha,hb,yes,no⟩
    unfold improved at *
    omega
  · intro h
    refine ⟨0,44,by decide,by decide,?_⟩
    unfold improved
    omega

theorem commonScans (abnormal normal : Nat)
    (ha : abnormal ≤ 46) (hn : normal ≤ 33) :
    abnormal + normal ≤ 79 ∧ 126 - (abnormal + normal) ≥ 47 := by omega

end SheetTrace.Scan

namespace SheetTrace.Alarm
-- Restricted to the reported non-severe stratum. Loss per missed case m,
-- per false alarm f. No causal claim about what acting would prevent.
theorem beatsUniform (m f : Nat) :
    (4*m + 44*f < 6*m ∧ 4*m + 44*f < 3363*f) ↔
    (22*f < m ∧ 4*m < 3319*f) := by omega

end SheetTrace.Alarm

namespace SheetTrace.Heterogeneity
-- ST-061. Units of 0.001. Gap at least 40 after rounding.
-- Each 95% interval half-width at most 25, so SE < 13 under a
-- conventional normal interval. q includes both squared residuals
-- with their inverse-variance weights, plus other nonnegative terms.
theorem twoCountryFloor (a b m q : Rat) (gap : 40 ≤ b-a)
    (weights : (a-m)*(a-m)+(b-m)*(b-m) ≤ 169*q) :
    800 ≤ 169*q := by
  have d : 0 ≤ (b-a-40)*(b-a+40) := by apply Rat.mul_nonneg <;> grind
  have s : 0 ≤ (a+b-2*m)*(a+b-2*m) := by
    rcases show 0 ≤ a+b-2*m ∨ a+b-2*m ≤ 0 by grind with h|h
    · exact Rat.mul_nonneg h h
    · have t : 0 ≤ (2*m-a-b)*(2*m-a-b) := by apply Rat.mul_nonneg <;> grind
      grind
  grind
end SheetTrace.Heterogeneity

namespace SheetTrace.Support
-- Missing rates can range from zero to one. On the unnormalised
-- percentage-point scale each unsupported row adds one unit of width.
theorem width (a b shared n : Rat) (identity : b - a = n - shared)
    (size : n = 425) (support : shared = 4) : b - a = 421 := by grind

-- ST-066. Eight-field partition, four shared rows. Observed numerator
-- after setting missing program rates to zero and missing control rates
-- to one is -43. Every intermediate total is reachable for fractional rates.
theorem compatible (d : Rat) :
    (∃ x : Rat, 0 ≤ x ∧ x ≤ 421 ∧ 425*d = -43+x) ↔
    -43 ≤ 425*d ∧ 425*d ≤ 378 := by
  constructor
  · rintro ⟨x,h1,h2,h3⟩
    grind
  · intro h
    exact ⟨425*d+43, by grind, by grind, by grind⟩
end SheetTrace.Support

namespace SheetTrace.Overlap
-- A cell records counts from the two arms. Refining a cell can only
-- reduce both empirical majority errors and exact common support.
abbrev Cell := Nat × Nat

def shared (c : Cell) := if c.1 = 0 ∨ c.2 = 0 then 0 else c.1 + c.2
def mistakes (c : Cell) := min c.1 c.2

theorem split (a b : Cell) :
    let joined : Cell := (a.1+b.1, a.2+b.2)
    shared a + shared b ≤ shared joined ∧
    mistakes a + mistakes b ≤ mistakes joined := by
  simp only [shared, mistakes]
  split <;> split <;> split <;> omega

theorem errorBudget (xs : List Cell) :
    2 * (xs.map mistakes).sum ≤ (xs.map shared).sum := by
  induction xs with
  | nil => simp
  | cons c xs ih =>
    have h : 2 * mistakes c ≤ shared c := by
      unfold shared mistakes
      split <;> omega
    simp only [List.map_cons, List.sum_cons]
    omega

theorem fourShared (xs : List Cell) (h : (xs.map shared).sum = 4) :
    (xs.map mistakes).sum ≤ 2 := by
  have := errorBudget xs
  omega
end SheetTrace.Overlap
