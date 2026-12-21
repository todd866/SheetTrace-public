#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
cargo test --offline
cargo build --offline
lean Diagnostic.lean
lean Decision.lean
lean Validation.lean
lean Score.lean
lean Thresholds.lean
lean Imputation.lean
lean Cox.lean
lean Followup.lean
lean Recognition.lean
lean OutcomeMargins.lean
lean Access.lean
lean Cohorts.lean
lean VisitCounts.lean
lean Conditioning.lean
lean ExposureSwap.lean
lean TwoStudyBound.lean
lean ShiftChain.lean
lean NestedCounts.lean
lean PairedMargins.lean
lean MatchedTail.lean
lean ComplementOdds.lean
lean OneGroup.lean
lean CardiacMargins.lean
lean RepeatedSplit.lean
lean ProxyWeight.lean
lean FisherTails.lean
lean Discharge.lean
lean Comorbidity.lean
lean TimeOrigin.lean
lean ResponseUnits.lean
lean FiveEvents.lean
lean NewsRate.lean
lean PredictiveDirection.lean
lean CombinedScreen.lean
python3 -m unittest -v
python3 - <<'PY'
import subprocess
rows=''.join(f'classify\t{e}\t{b}\n' for e in ('link','external','window','scaled') for b in ('false','true'))
rust=subprocess.check_output(['target/debug/sheettrace'],input=rows,text=True).splitlines()
lean=subprocess.check_output(['lean','--run','Policy.lean'],text=True).splitlines()
assert len(lean)==8 and lean==rust[:-1], (rust,lean)
print('Lean and Rust agree on all eight policy inputs')
PY
