-- ST-148. Bound people and repeated entries without linking people between studies.
namespace ResponseUnits

-- Two marker rows per sample, with repeated samples permitted within each report.
-- "shared" counts people in both reports in this window, if known.
theorem excess (n m a b shared : Nat) (ha : a ≤ n) (hb : b ≤ m)
    (hs : shared ≤ a) :
    2*n + 2*m - (a+b-shared) = n+m+(n-a)+(m-b)+shared := by omega

-- At 1–2 months Wu has 125 labels and Xiang contributes at most 31 people.
theorem early (b shared : Nat) (hb : b ≤ 31) (_hs : shared ≤ b) :
    125+b-shared ≤ 156 ∧ 2*185+2*31-(125+b-shared) ≥ 276 := by omega

-- Beyond six months even disjoint studies cannot yield 214 people.
theorem late (a b shared : Nat) (ha : a ≤ 13) (hb : b ≤ 76) (_hs : shared ≤ b) :
    a+b-shared ≤ 89 ∧ 2*13+2*94-(a+b-shared) ≥ 125 := by omega

-- The denominator difference is not an estimate of statistical bias.
#print axioms excess
#print axioms early
#print axioms late
end ResponseUnits
