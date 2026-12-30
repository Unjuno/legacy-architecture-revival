#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/scan"; rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt "$d/r305.cpp" -o "$p/scan"
python "$d/r305.py" "$out" "$p/scan"
python scripts/test_r304.py results/r304
python scripts/r305_analysis.py "$out" > "$out/summary.json"
