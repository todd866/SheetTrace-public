#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
cargo test --offline
cargo build --offline
for proof in lean/*.lean; do
  echo "$proof"
  lean "$proof"
done
python3 findings/build.py --check
python3 -m unittest discover -s tests -t . -v
python3 - <<"PY"
import subprocess
rows="".join(f"classify\t{e}\t{b}\n" for e in ("link","external","window","scaled") for b in ("false","true"))
rust=subprocess.check_output(["target/debug/sheettrace"],input=rows,text=True).splitlines()
lean=subprocess.check_output(["lean","--run","lean/Policy.lean"],text=True).splitlines()
assert len(lean)==8 and lean==rust[:-1], (rust,lean)
print("Lean and Rust agree on all eight policy inputs")
PY
