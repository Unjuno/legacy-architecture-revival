#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'if test -f "$p/bench"; then unlink "$p/bench"; fi; rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -ffp-contract=off "$d/r366.cpp" -o "$p/bench"
python "$d/r366.py" "$out" "$p/bench"
python scripts/r366_analysis.py "$out" > "$out/summary.json"
