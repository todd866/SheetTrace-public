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
