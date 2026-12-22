import Std

namespace SheetTrace.Score
abbrev Cell := Nat × Nat

def errors (xs : List Cell) := (xs.map fun c => min c.1 c.2).sum

def counts (xs : List Cell) : Cell :=
  ((xs.map Prod.fst).sum, (xs.map Prod.snd).sum)

theorem limit (xs : List Cell) :
    errors xs ≤ (counts xs).1 ∧ errors xs ≤ (counts xs).2 := by
  induction xs with
  | nil => simp [errors, counts]
  | cons c xs ih =>
    simp only [counts, errors, List.map_cons, List.sum_cons] at *
    omega

-- The first and last scores have just one possible binary profile each.
-- The other four score groups can be split arbitrarily.
theorem sharp (a b c d : List Cell)
    (ha : counts a = (15,69)) (hb : counts b = (28,65))
    (hc : counts c = (55,47)) (hd : counts d = (74,26)) :
    let e := min 2 54 + errors a + errors b + errors c + errors d + min 30 7
    9 ≤ e ∧ e ≤ 125 := by
  have A := limit a
  have B := limit b
  have C := limit c
  have D := limit d
  rw [ha] at A
  rw [hb] at B
  rw [hc] at C
  rw [hd] at D
  dsimp
  omega

def bit (i j : Nat) := (i / (2^j)) % 2

def profile (xs : List Cell) := (List.range 32).zip xs

def byScore (xs : List Cell) :=
  (List.range 6).map fun k => counts (((profile xs).filter fun p =>
    ((List.range 5).map (bit p.1)).sum == k).map Prod.snd)

def byComponent (xs : List Cell) :=
  (List.range 5).reverse.map fun j => counts (((profile xs).filter fun p =>
    bit p.1 j == 1).map Prod.snd)

def compatible (xs : List Cell) : Prop :=
  xs.length = 32 ∧
  byScore xs = [(2,54),(15,69),(28,65),(55,47),(74,26),(30,7)] ∧
  byComponent xs = [(144,90),(173,133),(106,70),(105,49),(154,137)]

set_option maxRecDepth 8192
set_option maxHeartbeats 2000000

def highError : List Cell := [
  (2, 54),(15, 69),(0, 0),(0, 0),(0, 0),(0, 6),(0, 0),(0, 0),
  (0, 0),(0, 2),(0, 0),(16, 16),(0, 4),(27, 27),(0, 0),(0, 0),
  (0, 0),(0, 0),(0, 0),(8, 0),(0, 0),(0, 0),(0, 0),(6, 6),
  (28, 53),(4, 4),(0, 0),(25, 0),(0, 0),(23, 0),(20, 20),(30, 7)]

theorem highErrorRealised : compatible highError ∧ errors highError = 125 := by
  unfold compatible
  decide

def lowError : List Cell := [
  (2, 54),(0, 55),(1, 0),(0, 0),(0, 0),(0, 0),(0, 0),(0, 0),
  (0, 14),(0, 33),(0, 0),(0, 16),(0, 6),(9, 0),(0, 0),(48, 0),
  (14, 0),(0, 0),(0, 26),(0, 0),(0, 0),(0, 0),(0, 0),(14, 0),
  (28, 0),(46, 0),(0, 0),(7, 0),(0, 31),(0, 26),(5, 0),(30, 7)]

theorem lowErrorRealised : compatible lowError ∧ errors lowError = 9 := by
  unfold compatible
  decide


def sufficient (xs : List Cell) :=
  (xs.map (fun c => c.1+c.2), (counts xs).1, (byComponent xs).map Prod.fst)

def commonA : List Cell := [
  (2, 54),(7, 34),(1, 1),(2, 10),(0, 1),(1, 2),(0, 1),(1, 0),
  (0, 25),(12, 12),(3, 3),(5, 5),(0, 10),(19, 19),(1, 0),(6, 1),
  (7, 8),(0, 15),(3, 4),(1, 0),(2, 3),(1, 0),(1, 0),(2, 2),
  (5, 5),(8, 7),(1, 0),(41, 15),(17, 16),(18, 8),(7, 0),(30, 7)]

def commonB : List Cell := [
  (2, 54),(0, 41),(0, 2),(0, 12),(0, 1),(3, 0),(0, 1),(0, 1),
  (0, 25),(0, 24),(0, 6),(0, 10),(10, 0),(38, 0),(0, 1),(7, 0),
  (15, 0),(0, 15),(0, 7),(0, 1),(5, 0),(1, 0),(1, 0),(4, 0),
  (10, 0),(15, 0),(0, 1),(56, 0),(0, 33),(0, 26),(7, 0),(30, 7)]

theorem sharedFit : compatible commonA ∧ compatible commonB ∧
    errors commonA = 125 ∧ errors commonB = 9 ∧
    sufficient commonA = sufficient commonB := by
  unfold compatible
  decide

-- Profile 11100 has opposite strict majority labels in the two worlds.
def majority (xs : List Cell) : Bool :=
  let c := xs[28]?.getD (0,0)
  decide (c.1 > c.2)

theorem noDecoder (f : (List Nat × Nat × List Nat) → Bool) :
    ¬ (f (sufficient commonA) = majority commonA ∧
       f (sufficient commonB) = majority commonB) := by
  rintro ⟨ha, hb⟩
  rw [sharedFit.2.2.2.2, hb] at ha
  exact (by decide : majority commonB ≠ majority commonA) ha

end SheetTrace.Score

namespace SheetTrace.Prone
-- Use one common population, horizon and definition of ICU admission.
-- Each union is deaths plus ICU survivors.
theorem compatibility (pp np bothPP bothNP : Nat)
    (a : pp + np = 60) (b : 23 + pp = 39 + bothPP)
    (c : 102 + np = 124 + bothNP)
    :
    16 ≤ pp ∧ pp ≤ 38 ∧ 22 ≤ np ∧ np ≤ 44 ∧
    bothPP + bothNP = 22 ∧ pp < 39 ∧ pp + np < 39 + 32 := by omega

theorem matched (rows : Nat) (total : rows = 114)
    (exclusive : 66 + 48 + 27 + 7 ≤ rows) : False := by omega
end SheetTrace.Prone
