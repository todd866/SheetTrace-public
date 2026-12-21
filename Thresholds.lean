import Std

namespace SheetTrace.Cutoff

theorem halfStep (x : Nat) : 2*x ≥ 11 ↔ x ≥ 6 := by omega

-- Published rates rounded to a whole percent, allowing both boundary ties.
def pct (x n r : Nat) := (2*r-1)*n ≤ 200*x ∧ 200*x ≤ (2*r+1)*n

theorem six (tp fp tn fn : Nat) (size : tp+fp+tn+fn = 301)
    (se : pct tp (tp+fn) 64) (sp : pct tn (tn+fp) 82)
    (ppv : pct tp (tp+fp) 81) (npv : pct tn (tn+fn) 66) :
    129 ≤ tp+fp ∧ tp+fp ≤ 130 := by
  unfold pct at *
  by_cases h100 : tp ≤ 100
  · omega
  by_cases h101 : tp ≤ 101
  · omega
  by_cases h102 : tp ≤ 102
  · omega
  by_cases h103 : tp ≤ 103
  · omega
  by_cases h104 : tp ≤ 104
  · omega
  by_cases h105 : tp ≤ 105
  · omega
  by_cases h106 : tp ≤ 106
  · omega
  by_cases h107 : tp ≤ 107
  · omega
  by_cases h108 : tp ≤ 108
  · omega
  omega

theorem fiveHalf (tp fp tn fn : Nat) (size : tp+fp+tn+fn = 301)
    (se : pct tp (tp+fn) 71) (sp : pct tn (tn+fp) 78)
    (ppv : pct tp (tp+fp) 79) (npv : pct tn (tn+fn) 70) :
    145 ≤ tp+fp ∧ tp+fp ≤ 146 := by
  unfold pct at *
  by_cases h110 : tp ≤ 110
  · omega
  by_cases h111 : tp ≤ 111
  · omega
  by_cases h112 : tp ≤ 112
  · omega
  by_cases h113 : tp ≤ 113
  · omega
  by_cases h114 : tp ≤ 114
  · omega
  by_cases h115 : tp ≤ 115
  · omega
  by_cases h116 : tp ≤ 116
  · omega
  by_cases h117 : tp ≤ 117
  · omega
  by_cases h118 : tp ≤ 118
  · omega
  by_cases h119 : tp ≤ 119
  · omega
  by_cases h120 : tp ≤ 120
  · omega
  omega

-- Positive means classified above threshold, not a positive infection test.
def tenths (x n r : Nat) := (2*r-1)*n ≤ 2000*x ∧ 2000*x ≤ (2*r+1)*n

theorem changingBase (n cases pos3 tp3 pos6 tp6 : Nat) (hn : 0 < n)
    (s3 : tenths tp3 cases 950) (p3 : tenths tp3 pos3 75)
    (r3 : tenths pos3 n 728)
    (s6 : tenths tp6 cases 711) (p6 : tenths tp6 pos6 166)
    (r6 : tenths pos6 n 267) : False := by
  unfold tenths at *
  omega

end SheetTrace.Cutoff
