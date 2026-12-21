-- Inclusive half-cent endpoints allow either tie convention.
namespace ComplementOdds
def fits (a b cents : Nat) : Prop :=
  b ≤ 249 ∧
  (2*cents-1)*((239-a)*b) ≤ 200*(a*(249-b)) ∧
  200*(a*(249-b)) ≤ (2*cents+1)*((239-a)*b)

theorem taf (b : Nat) : fits 128 b 156 ↔ b = 106 := by
  unfold fits
  omega

theorem insti (b : Nat) : fits 175 b 91 ↔ b = 187 := by
  unfold fits
  omega

theorem control (b : Nat) : fits 198 b 98 ↔ b = 207 := by
  unfold fits
  omega
end ComplementOdds
